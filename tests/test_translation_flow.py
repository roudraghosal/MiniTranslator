import os
import sys
import types

# Ensure project root is on sys.path so tests can import translator_app
ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
if ROOT not in sys.path:
    sys.path.insert(0, ROOT)

# We'll monkeypatch the transformers classes used by translator_app
import importlib

import translator_app as app


def test_translation_flow_monkeypatch(monkeypatch):
    # Create fake tokenizer and model
    class FakeTokenizer:
        def __call__(self, text, return_tensors=None, padding=None):
            return {"input_ids": [1, 2, 3]}

        def decode(self, tokens, skip_special_tokens=True):
            return "FAKE_TRANSLATION"

    class FakeModel:
        def generate(self, **kwargs):
            return [[0, 1, 2]]

    # Monkeypatch load_model to inject fake tokenizer/model
    def fake_load():
        app.tokenizer = FakeTokenizer()
        app.model = FakeModel()

    monkeypatch.setattr(app, "load_model", fake_load)

    out = app.translate_text("Hello world")
    assert out == "FAKE_TRANSLATION"
