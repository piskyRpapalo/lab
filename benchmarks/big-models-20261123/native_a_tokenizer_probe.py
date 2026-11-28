"""A-REF-v1 tokenizer feasibility probe; synthetic CPU only, no corpus admission.

Reuses SentencePiece 0.2.1, never reads files, accepts no inputs, never saves a
model. Small fixture vocabulary is not the target Native 8192 vocabulary.
Run: python native_a_tokenizer_probe.py [--byte-bpe]
Byte-level mode reuses tokenizers 0.22.2; no new production dependency.
"""
import hashlib
import io
import json
import unicodedata

TRAIN = (
    'Acho estado acción NO_DATA causa fuente',
    'Olá, mundo. Informação e ação.',
    'State: measured. Source: local.',
    '{"state":"NO_DATA","cause":"missing"}',
    'á é í ó ú ç ñ Ελληνικά 中文 🦀',
    '  spaces   retained ',
)
# Exposed probes, not DEV or HOLDOUT; includes a TRAIN positive control.
PROBES = (
    '  spaces   retained ', 'a\nb\t c', '{"x": "á"}', '🦀',
    'ação — ação', 'e\u0301', '未見 🧬', 'NO_DATA(cause)',
    'x▁y', 'a\x00b',
)


def fit(kind):
    import sentencepiece as spm
    buf = io.BytesIO()
    spm.SentencePieceTrainer.train(
        sentence_iterator=iter(TRAIN * 40), model_writer=buf,
        model_type=kind, vocab_size=512, byte_fallback=True,
        normalization_rule_name='identity', add_dummy_prefix=False,
        remove_extra_whitespaces=False, split_by_whitespace=False,
        shuffle_input_sentence=False, num_threads=1, hard_vocab_limit=False,
        minloglevel=2,
    )
    return buf.getvalue()


def run():
    import sentencepiece as spm
    if not __debug__:
        raise RuntimeError('assertions must be enabled')
    out = {}
    for kind in ('bpe', 'unigram'):
        first, second = fit(kind), fit(kind)
        assert first == second, 'tokenizer bytes not reproducible'
        proc = spm.SentencePieceProcessor(model_proto=first)
        rows = []
        for index, text in enumerate(PROBES):
            normalized = unicodedata.normalize('NFC', text)
            ids = proc.encode(normalized)
            assert all(0 <= x < 8192 for x in ids)
            assert proc.unk_id() not in ids
            rows.append({'case': index, 'tokens': len(ids),
                         'roundtrip': proc.decode(ids) == normalized})
        assert all(row['roundtrip'] for row in rows[:8])
        # Literal U+2581 collides with the whitespace representation. Report
        # this negative; never silently normalize it or admit the tokenizer.
        assert not rows[8]['roundtrip'], 'recheck whitespace collision'
        out[kind] = {'vocab': proc.vocab_size(), 'sha256': hashlib.sha256(first).hexdigest(),
                     'reproducible': True, 'roundtrip': sum(r['roundtrip'] for r in rows),
                     'cases': rows, 'admission': 'NO_DATA(lossless_marker_collision)'}
    return {'scope': 'synthetic_tokenizer_fixture', 'library': spm.__version__,
            'train_rows': len(TRAIN) * 40, 'native_rows': 0, 'holdout_access': False,
            'target_vocab': 8192, 'requested_fixture_vocab': 512, 'results': out}


def run_byte_bpe():
    """Reversible byte-level probe; preserve raw Unicode, not just NFC."""
    import tokenizers
    from tokenizers import Tokenizer, models, pre_tokenizers, decoders, trainers

    if not __debug__:
        raise RuntimeError('assertions must be enabled')

    def fit_byte_bpe():
        tok = Tokenizer(models.BPE())
        tok.pre_tokenizer = pre_tokenizers.ByteLevel(add_prefix_space=False)
        tok.decoder = decoders.ByteLevel()
        tok.train_from_iterator(
            TRAIN * 40,
            trainer=trainers.BpeTrainer(
                vocab_size=512,
                initial_alphabet=sorted(pre_tokenizers.ByteLevel.alphabet()),
                show_progress=False,
            ),
        )
        return tok

    first, second = fit_byte_bpe(), fit_byte_bpe()
    assert first.to_str() == second.to_str(), 'tokenizer bytes not reproducible'
    assert all(first.token_to_id(c) is not None for c in pre_tokenizers.ByteLevel.alphabet())
    probes = PROBES + ('<pad><bos><eos>', '\r\n\u200d\u200b', '\ufeff', '\U0010ffff', '')
    rows = []
    for index, text in enumerate(probes):
        enc = first.encode(text, add_special_tokens=False)
        assert all(0 <= i < first.get_vocab_size() for i in enc.ids)
        rows.append({'case': index, 'tokens': len(enc.ids),
                     'roundtrip': first.decode(enc.ids, skip_special_tokens=False) == text})
    assert all(row['roundtrip'] for row in rows)
    return {'scope': 'synthetic_cpu_only', 'version': tokenizers.__version__,
            'vocab': first.get_vocab_size(),
            'sha256': hashlib.sha256(first.to_str().encode()).hexdigest(),
            'cases': rows, 'reproducible': True, 'native_rows': 0,
            'holdout_access': False, 'admission': 'NO_DATA(authorized_native_manifest_missing)'}


if __name__ == '__main__':
    import sys
    if sys.argv[1:] not in ([], ['--byte-bpe']):
        raise SystemExit('usage: native_a_tokenizer_probe.py [--byte-bpe]')
    result = run_byte_bpe() if sys.argv[1:] else run()
    print(json.dumps(result, sort_keys=True, allow_nan=False))
