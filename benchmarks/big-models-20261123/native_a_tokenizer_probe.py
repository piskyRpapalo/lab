"""A-REF-v1 tokenizer feasibility probe; synthetic CPU only, no corpus admission.

Reuses SentencePiece 0.2.1, never reads files, accepts no inputs, never saves a
model. Small fixture vocabulary is not the target Native 8192 vocabulary.
Run: python native_a_tokenizer_probe.py
"""
import hashlib
import io
import json
import unicodedata

import sentencepiece as spm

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


if __name__ == '__main__':
    print(json.dumps(run(), sort_keys=True, allow_nan=False))
