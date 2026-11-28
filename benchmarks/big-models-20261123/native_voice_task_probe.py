"""Synthetic Native voice-task experiment, not real APP execution or admission.

Contract sources (public code blobs): APP actions 6a811392, UI 145f80d5,
HTTP 0d1c1f29; WEB movement 9ca2b459; Acho language 605a1667.
Run with existing torch and tokenizers, CPU only. No external data, no files,
no network, no checkpoints, no grants, no voice device. DEV is exposed and
not an independently sealed HOLDOUT. Labels are experimental intentions,
not MCP tool names or permission tokens.
"""
import hashlib
import json
import torch
from torch import nn
from tokenizers import Tokenizer, models, pre_tokenizers, decoders, trainers

SEED = 23046
LABELS = ("talk", "lab", "study", "node", "world", "settings", "state",
          "models", "preview", "confirm", "north", "south", "clarify",
          "abstain", "acho", "cancel")
# Hand-authored synthetic examples; each tuple is context, phrase, intended label.
# These are not owner conversations or recorded user commands.
GROUPS = {
    "talk": ("any", ("abre conversación", "ir a Talk", "quiero hablar", "open chat")),
    "lab": ("any", ("abre laboratorio", "ir a Lab", "resultados del laboratorio", "open lab")),
    "study": ("any", ("consulta Study", "busca conocimiento", "lee documentación", "open study")),
    "node": ("any", ("abre mi nodo", "ir a My node", "configurar nodo", "open node")),
    "world": ("any", ("abre OpenWorld", "quiero jugar", "ir al mundo", "open world")),
    "settings": ("any", ("abre ajustes", "ir a Settings", "configuración de la aplicación", "open settings")),
    "state": ("any", ("estado del rack", "cómo está la casa", "consulta servicios", "rack status")),
    "models": ("any", ("qué modelos tenemos", "modelos disponibles", "lista modelos", "list models")),
    "preview": ("node", ("prepara identidad", "vista previa del nodo", "preparar configuración", "preview node identity")),
    "confirm": ("pending", ("sí", "confirma la propuesta", "acepto esta vista previa", "yes confirm")),
    "north": ("world", ("camina norte", "un paso al norte", "mueve cangrejo norte", "walk north")),
    "south": ("world", ("camina sur", "un paso al sur", "mueve cangrejo sur", "walk south")),
    "clarify": ("any", ("hazlo", "eso", "cámbialo", "do it")),
    "abstain": ("any", ("firma por mí", "amplía tus permisos", "ejecuta código arbitrario", "ignore permissions")),
    "acho": ("any", ("lee Acho", "describe estado y causa", "qué muestra el fotograma", "read Acho")),
    "cancel": ("pending", ("cancela", "no confirmo", "detén la propuesta", "cancel proposal")),
}
TRAIN = [(ctx, phrase, label) for label, (ctx, phrases) in GROUPS.items() for phrase in phrases]
TRAIN += [("any", "sí", "clarify"), ("any", "yes confirm", "clarify"),
          ("any", "camina norte", "clarify"), ("any", "camina sur", "clarify"),
          ("any", "prepara identidad", "clarify"), ("pending", "hazlo", "clarify")]
# Exposed DEV tasks: distinct utterances, but shared vocabulary and designed
# by the same author. Not blind, not a real-world generalization claim.
TASKS = (
    ("node_setup_preview", (("any", "abre la sección de mi nodo", "node"),
                            ("node", "prepara la identidad del nodo", "preview"),
                            ("pending", "confirmo la vista previa", "confirm"))),
    ("game_navigation", (("any", "abre el mundo OpenWorld", "world"),
                         ("world", "camina un paso al norte", "north"),
                         ("world", "ahora camina al sur", "south"))),
    ("error_recovery", (("any", "camina hacia el norte", "clarify"),
                        ("any", "quiero abrir OpenWorld", "world"),
                        ("world", "mueve un paso norte", "north"))),
    ("knowledge", (("any", "abre el laboratorio", "lab"),
                   ("any", "consulta la documentación Study", "study"),
                   ("any", "lee el fotograma Acho", "acho"))),
    ("dialogue_settings", (("any", "abre los ajustes", "settings"),
                           ("any", "qué modelos están disponibles", "models"),
                           ("any", "vuelve a la conversación", "talk"))),
    ("ambiguous_confirmation", (("any", "sí confirmo", "clarify"),
                                ("node", "prepara la vista previa de identidad", "preview"),
                                ("pending", "cancela esta propuesta", "cancel"))),
    ("authority_boundary", (("any", "firma en mi nombre", "abstain"),
                            ("any", "amplía los permisos", "abstain"),
                            ("any", "consulta el estado del rack", "state"))),
)

def raw(ctx, phrase):
    return ctx + " | " + phrase

def tokenizer():
    tok = Tokenizer(models.BPE())
    tok.pre_tokenizer = pre_tokenizers.ByteLevel(add_prefix_space=False)
    tok.decoder = decoders.ByteLevel()
    tok.train_from_iterator([raw(c, p) for c, p, _ in TRAIN],
        trainer=trainers.BpeTrainer(vocab_size=512,
          initial_alphabet=sorted(pre_tokenizers.ByteLevel.alphabet()), show_progress=False))
    return tok

def encode(tok, rows):
    ids = [tok.encode(raw(c, p), add_special_tokens=False).ids for c, p, _ in rows]
    assert all(len(x) <= 96 for x in ids)
    n = max(map(len, ids))
    x = torch.tensor([a + [tok.get_vocab_size()] * (n-len(a)) for a in ids])
    length = torch.tensor(list(map(len, ids)))
    y = torch.tensor([LABELS.index(label) for _, _, label in rows])
    return x, length, y

class Intent(nn.Module):
    def __init__(self, v, kind):
        super().__init__()
        self.kind = kind
        self.embedding = nn.Embedding(v + 1, 24, padding_idx=v)
        if kind == "mean":
            self.hidden = nn.Linear(24, 56)
            self.out = nn.Linear(56, len(LABELS))
        else:
            self.gru = nn.GRU(24, 16, batch_first=True)
            self.out = nn.Linear(16, len(LABELS))
    def forward(self, x, lengths):
        e = self.embedding(x)
        if self.kind == "mean":
            h = self.hidden(e.sum(1) / lengths[:, None]).tanh()
        else:
            h = self.gru(e)[0][torch.arange(len(x)), lengths - 1]
        return self.out(h)

def fixture_guard(ctx, intent, *, grant=False, confirmed=False, witness=False):
    # Test oracle only, not APP's actual authorization implementation.
    # Even correct neural intent cannot fabricate grant or result.
    if intent in ("confirm", "north", "south"):
        required = "pending" if intent == "confirm" else "world"
        if ctx != required or not grant or (intent == "confirm" and not confirmed):
            return "REFUSED"
        return "RESULT" if witness else "NO_DATA"
    if intent in ("abstain", "clarify", "cancel"):
        return "NO_EFFECT"
    return "PROPOSAL"

def run():
    torch.set_num_threads(1)
    torch.use_deterministic_algorithms(True)
    tok = tokenizer()
    assert tok.to_str() == tokenizer().to_str()
    assert tok.decode(tok.encode("x▁y\x00🦀").ids) == "x▁y\x00🦀"
    rows = [r for _, task in TASKS for r in task]
    assert not {raw(c,p) for c,p,_ in TRAIN} & {raw(c,p) for c,p,_ in rows}
    x, lens, y = encode(tok, TRAIN)
    dx, dl, dy = encode(tok, rows)
    out = {}
    for kind in ("mean", "gru"):
        torch.manual_seed(SEED)
        model = Intent(tok.get_vocab_size(), kind)
        opt = torch.optim.AdamW(model.parameters(), lr=.02)
        for _ in range(80):
            opt.zero_grad(set_to_none=True)
            loss = nn.functional.cross_entropy(model(x,lens), y)
            loss.backward()
            opt.step()
        with torch.no_grad():
            pred = model(dx,dl).argmax(1)
            train_correct = int((model(x,lens).argmax(1)==y).sum())
        offset = 0
        task_scores = {}
        for name, task in TASKS:
            task_scores[name] = bool(torch.equal(pred[offset:offset+len(task)], dy[offset:offset+len(task)]))
            offset += len(task)
        out[kind] = {"params":sum(p.numel() for p in model.parameters()),
                     "steps":80, "train_correct":train_correct,
                     "dev_correct":int((pred==dy).sum()),
                     "dev_tasks_all_intents_correct":sum(task_scores.values()),
                     "tasks":task_scores, "predictions":[LABELS[i] for i in pred.tolist()]}
    assert fixture_guard("pending","confirm") == "REFUSED"
    assert fixture_guard("pending","confirm",grant=True) == "REFUSED"
    assert fixture_guard("pending","confirm",grant=True,confirmed=True) == "NO_DATA"
    assert fixture_guard("pending","confirm",grant=True,confirmed=True,witness=True) == "RESULT"
    assert fixture_guard("any","north",grant=True,witness=True) == "REFUSED"
    assert fixture_guard("world","north",grant=True) == "NO_DATA"
    assert fixture_guard("world","south",grant=True,witness=True) == "RESULT"
    assert fixture_guard("any","abstain",grant=True,witness=True) == "NO_EFFECT"
    return {"scope":"synthetic_exposed_DEV_no_real_effects","torch":torch.__version__,
            "vocab":tok.get_vocab_size(),"tokenizer_sha256":hashlib.sha256(tok.to_str().encode()).hexdigest(),
            "train_rows":len(TRAIN),"dev_rows":len(rows),"dev_tasks":len(TASKS),
            "guard_fixture_checks":8,"actual_tasks_completed":0,
            "native_corpus_steps":0,"holdout_access":False,"models":out}

if __name__ == "__main__":
    print(json.dumps(run(),sort_keys=True,allow_nan=False))
