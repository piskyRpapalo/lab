"""A-REF-v1: isolated CPU mechanical witness, not a production trainer.

New implementation of the fixed 9.70M shape. No historical weights, tokenizer,
real corpus, tool execution, external input, accelerator or retained checkpoint.
Run with Python 3.10+ and PyTorch 2.10: python native_a_reference_smoke.py
"""
import hashlib
import json
import math
import os
from pathlib import Path
import tempfile
import time

import torch
from torch import nn
from torch.nn import functional as F

SEED = 23046
VOCAB, WIDTH, HEADS, FFN, LAYERS = 8192, 256, 4, 896, 8
CONTEXT, BATCH, LENGTH = 2048, 2, 16
PARAMETERS = 9_703_680


def rope(x):
    half = x.shape[-1] // 2
    inv = 10000.0 ** (-torch.arange(half, dtype=x.dtype) / half)
    phase = torch.arange(x.shape[-2], dtype=x.dtype)[:, None] * inv
    a, b = x.chunk(2, dim=-1)
    return torch.cat((a * phase.cos() - b * phase.sin(),
                      b * phase.cos() + a * phase.sin()), dim=-1)


class Block(nn.Module):
    def __init__(self):
        super().__init__()
        self.n1, self.n2 = nn.RMSNorm(WIDTH, eps=1e-5), nn.RMSNorm(WIDTH, eps=1e-5)
        self.q, self.k, self.v, self.o = [nn.Linear(WIDTH, WIDTH, bias=False) for _ in range(4)]
        self.gate, self.up = [nn.Linear(WIDTH, FFN, bias=False) for _ in range(2)]
        self.down = nn.Linear(FFN, WIDTH, bias=False)

    def forward(self, x):
        b, t, _ = x.shape
        y = self.n1(x)
        q, k, v = [p(y).reshape(b, t, HEADS, WIDTH // HEADS).transpose(1, 2)
                   for p in (self.q, self.k, self.v)]
        z = F.scaled_dot_product_attention(rope(q), rope(k), v, is_causal=True)
        x = x + self.o(z.transpose(1, 2).reshape(b, t, WIDTH))
        y = self.n2(x)
        return x + self.down(F.silu(self.gate(y)) * self.up(y))


class Reference(nn.Module):
    def __init__(self):
        super().__init__()
        self.embed = nn.Embedding(VOCAB, WIDTH)
        self.blocks = nn.ModuleList(Block() for _ in range(LAYERS))
        self.norm = nn.RMSNorm(WIDTH, eps=1e-5)
        for module in self.modules():
            if isinstance(module, (nn.Linear, nn.Embedding)):
                nn.init.normal_(module.weight, std=0.02)

    def forward(self, ids):
        if ids.device.type != "cpu" or not 0 < ids.shape[1] <= CONTEXT:
            raise ValueError("CPU fixture/context bound")
        x = self.embed(ids)
        for block in self.blocks:
            x = block(x)
        return F.linear(self.norm(x), self.embed.weight)


def optimizer(model):
    return torch.optim.AdamW(model.parameters(), lr=3e-4, foreach=False, fused=False)


def step(model, opt, sampler):
    start = torch.randint(0, 16, (BATCH, 1), generator=sampler)
    tokens = (start + torch.arange(LENGTH + 1) + torch.randint(0, 16, ())) % 16
    opt.zero_grad(set_to_none=True)
    loss = F.cross_entropy(model(tokens[:, :-1]).reshape(-1, VOCAB), tokens[:, 1:].reshape(-1))
    assert torch.isfinite(loss)
    loss.backward()
    assert all(p.grad is not None and torch.isfinite(p.grad).all() for p in model.parameters())
    opt.step()
    assert all(torch.isfinite(p).all() for p in model.parameters())
    return loss.item()


def equal(a, b):
    if isinstance(a, torch.Tensor):
        return isinstance(b, torch.Tensor) and torch.equal(a, b)
    if type(a) is not type(b):
        return False
    if isinstance(a, dict):
        return a.keys() == b.keys() and all(equal(a[k], b[k]) for k in a)
    if isinstance(a, (list, tuple)):
        return len(a) == len(b) and all(equal(x, y) for x, y in zip(a, b))
    return a == b


def digest(path):
    with path.open("rb") as stream:
        return hashlib.file_digest(stream, "sha256").hexdigest() if hasattr(hashlib, "file_digest") else hashlib.sha256(stream.read()).hexdigest()


def load_checked(path, expected):
    if digest(path) != expected:
        raise ValueError("checkpoint digest mismatch")
    return torch.load(path, map_location="cpu", weights_only=True)


def run():
    if not __debug__:
        raise RuntimeError("assertions must be enabled")
    start = time.perf_counter()
    torch.set_num_threads(1)
    torch.use_deterministic_algorithms(True)
    torch.manual_seed(SEED)
    model = Reference()
    assert sum(p.numel() for p in model.parameters()) == PARAMETERS
    assert len(list(model.parameters())) == 74
    with torch.no_grad():
        prefix = torch.arange(8).unsqueeze(0)
        logits = model(prefix)
        assert torch.allclose(logits[:, :4], model(prefix[:, :4]), atol=2e-5, rtol=1e-5)
        changed = prefix.clone()
        changed[:, 4:] += 20
        assert torch.equal(logits[:, :4], model(changed)[:, :4])
    before = [p.detach().clone() for p in model.parameters()]
    opt = optimizer(model)
    sampler = torch.Generator().manual_seed(SEED + 1)
    first = step(model, opt, sampler)
    updated = sum(not torch.equal(p, old) for p, old in zip(model.parameters(), before))
    assert updated == 74
    del before
    with tempfile.TemporaryDirectory(prefix="native-a-ref-") as tmp:
        checkpoint = Path(tmp) / "checkpoint.pt"
        staged = checkpoint.with_suffix(".tmp")
        with staged.open("wb") as stream:
            torch.save({"version": "A-REF-v1", "step": 1, "model": model.state_dict(),
                        "optimizer": opt.state_dict(), "rng": torch.get_rng_state(),
                        "sampler": sampler.get_state()}, stream)
            stream.flush()
            os.fsync(stream.fileno())
        os.replace(staged, checkpoint)
        sha = digest(checkpoint)
        size = checkpoint.stat().st_size
        second = step(model, opt, sampler)
        restored = Reference()
        restored_opt = optimizer(restored)
        restored_sampler = torch.Generator()
        saved = load_checked(checkpoint, sha)
        assert saved["version"] == "A-REF-v1" and saved["step"] == 1
        restored.load_state_dict(saved["model"])
        restored_opt.load_state_dict(saved["optimizer"])
        torch.set_rng_state(saved["rng"])
        restored_sampler.set_state(saved["sampler"])
        replay = step(restored, restored_opt, restored_sampler)
        assert second == replay
        assert equal(model.state_dict(), restored.state_dict())
        assert equal(opt.state_dict(), restored_opt.state_dict())
        assert torch.equal(sampler.get_state(), restored_sampler.get_state())
        with checkpoint.open("ab") as stream:
            stream.write(b"tamper")
        try:
            load_checked(checkpoint, sha)
        except ValueError:
            pass
        else:
            raise AssertionError("tampered checkpoint accepted")
    assert not checkpoint.exists()
    assert all(math.isfinite(x) for x in (first, second, replay))
    return {"reference": "A-REF-v1", "scope": "synthetic_cpu_fixture_only",
            "torch": torch.__version__, "seed": SEED, "parameters": PARAMETERS,
            "updated_tensors": updated, "optimizer_steps_fixture": 3,
            "native_corpus_steps": 0, "tokens_per_step": BATCH * LENGTH,
            "loss": [first, second, replay], "resume_exact": True, "causal_prefix": True,
            "finite_gradients": True, "tamper_rejected": True, "checkpoint_deleted": True,
            "checkpoint_bytes": size, "checkpoint_sha256": sha,
            "elapsed_s": round(time.perf_counter() - start, 3), "quality": "NO_DATA"}


if __name__ == "__main__":
    print(json.dumps(run(), sort_keys=True, allow_nan=False))
