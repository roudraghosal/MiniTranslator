import os
import sys
import pytest

# Add project root to sys.path so pytest can import translator_app when tests run
ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
if ROOT not in sys.path:
    sys.path.insert(0, ROOT)

from translator_app import translate_text


def test_translate_empty_returns_empty():
    assert translate_text("") == ""
    assert translate_text("   ") == ""


# Basic smoke test (won't download model because we call with empty input)
def test_translate_small_text_skips_download(monkeypatch):
    # prevent model loading by monkeypatching load_model to raise if called
    import translator_app as app

    def fake_load():
        raise RuntimeError("load_model should not be called for empty input")

    monkeypatch.setattr(app, "load_model", fake_load)
    assert app.translate_text("") == ""
