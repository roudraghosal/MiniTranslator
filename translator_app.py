"""
🌐 Mini Language Translator — English ↔ Regional Language
---------------------------------------------------------
Implements two interfaces:
  1. CLI Translator (run in console)
  2. Flask Web App (localhost:5000)

Change the 'model_name' variable below to switch language pair.
"""

from flask import Flask, render_template_string, request
# transformers imports are performed lazily inside load_model()

# ---------------------------------------------------------------
#  CONFIGURATION
# ---------------------------------------------------------------

# Supported language models (choose one)
LANGUAGE_MODELS = {
    "hindi": "Helsinki-NLP/opus-mt-en-hi",
    "tamil": "Helsinki-NLP/opus-mt-en-ta",
    "telugu": "Helsinki-NLP/opus-mt-en-te",
    "marathi": "Helsinki-NLP/opus-mt-en-mr",
    "bengali": "Helsinki-NLP/opus-mt-en-bn",
}

# Default target language (can be overridden via CLI)
TARGET_LANGUAGE = "hindi"
model_name = LANGUAGE_MODELS[TARGET_LANGUAGE]

# Lazy-load tokenizer and model to avoid heavy downloads on import (helps tests and quick runs)
tokenizer = None
model = None

def load_model():
    """Load tokenizer and model only when needed."""
    global tokenizer, model
    if tokenizer is None or model is None:
        # local import so tests that don't need the model can run without transformers installed
        print(f"🔄 Loading model for English → {TARGET_LANGUAGE.capitalize()} ...")
        from transformers import MarianMTModel, MarianTokenizer
        tokenizer = MarianTokenizer.from_pretrained(model_name)
        model = MarianMTModel.from_pretrained(model_name)
        print("✅ Model loaded successfully!\n")


def set_target_language(lang: str):
    """Change the target language at runtime and reset model/tokenizer."""
    global TARGET_LANGUAGE, model_name, tokenizer, model
    if lang not in LANGUAGE_MODELS:
        raise ValueError(f"Unsupported language: {lang}. Supported: {list(LANGUAGE_MODELS.keys())}")
    if lang != TARGET_LANGUAGE:
        TARGET_LANGUAGE = lang
        model_name = LANGUAGE_MODELS[TARGET_LANGUAGE]
        # drop loaded model so next translate will load new one
        tokenizer = None
        model = None


# ---------------------------------------------------------------
#  TRANSLATION FUNCTION
# ---------------------------------------------------------------

def translate_text(text: str) -> str:
    """Translate English text to target language using MarianMT model."""
    if not text or not text.strip():
        return ""

    # ensure model is loaded lazily
    load_model()

    inputs = tokenizer(text, return_tensors="pt", padding=True)
    translated_tokens = model.generate(**inputs, max_length=100)
    translated_text = tokenizer.decode(translated_tokens[0], skip_special_tokens=True)
    return translated_text


# ---------------------------------------------------------------
#  CLI MODE — Console Translator
# ---------------------------------------------------------------

def run_cli_mode():
    print("🌐 Mini Translator CLI")
    print(f"English → {TARGET_LANGUAGE.capitalize()}")
    print("Type 'q' to quit.\n")
    while True:
        text = input("Enter English text: ").strip()
        if text.lower() == "q":
            print("👋 Exiting translator. Goodbye!")
            break
        translation = translate_text(text)
        print(f"→ {TARGET_LANGUAGE.capitalize()}: {translation}\n")


def run_cli_noninteractive(text: str, language: str | None = None) -> str:
    """Translate a single text and return translation (no interactive prompts)."""
    if language:
        set_target_language(language)
    return translate_text(text)


# ---------------------------------------------------------------
#  WEB MODE — Flask App
# ---------------------------------------------------------------

app = Flask(__name__)

HTML_TEMPLATE = """
<!DOCTYPE html>
<html>
<head>
    <title>Mini Language Translator</title>
    <style>
        body { font-family: Arial, sans-serif; margin: 50px; background: #f8f9fa; }
        h1 { color: #333; }
        form { margin-bottom: 20px; }
        textarea { width: 100%; height: 100px; font-size: 16px; }
        button { padding: 10px 20px; background: #007bff; border: none; color: white; cursor: pointer; border-radius: 5px; }
        button:hover { background: #0056b3; }
        .result { background: #fff; padding: 15px; border-radius: 5px; box-shadow: 0 0 5px rgba(0,0,0,0.1); }
    </style>
</head>
<body>
    <h1>🌐 Mini Language Translator (English → {{ language }})</h1>
    <form method="POST">
        <textarea name="text" placeholder="Enter English text...">{{ text or '' }}</textarea><br><br>
        <button type="submit">Translate</button>
    </form>
    {% if translation %}
        <div class="result">
            <h3>→ Translation:</h3>
            <p>{{ translation }}</p>
        </div>
    {% endif %}
</body>
</html>
"""

@app.route("/", methods=["GET", "POST"])
def home():
    translation = None
    text = None
    if request.method == "POST":
        text = request.form["text"]
        translation = translate_text(text)
    return render_template_string(HTML_TEMPLATE, translation=translation, text=text, language=TARGET_LANGUAGE.capitalize())


# ---------------------------------------------------------------
#  MAIN ENTRY POINT
# ---------------------------------------------------------------

if __name__ == "__main__":
    import argparse

    parser = argparse.ArgumentParser(description="Mini Language Translator")
    parser.add_argument("--mode", choices=["cli", "web", "translate"], default="cli", help="Run mode")
    parser.add_argument("--language", choices=list(LANGUAGE_MODELS.keys()), help="Target language")
    parser.add_argument("--text", help="Text to translate (use with --mode translate)")
    parser.add_argument("--host", default="127.0.0.1", help="Host for web mode")
    parser.add_argument("--port", type=int, default=5000, help="Port for web mode")
    args = parser.parse_args()

    if args.language:
        set_target_language(args.language)

    if args.mode == "cli":
        run_cli_mode()
    elif args.mode == "translate":
        if not args.text:
            print("Provide --text when using --mode translate")
        else:
            out = run_cli_noninteractive(args.text)
            print(out)
    elif args.mode == "web":
        print(f"🌍 Starting web app at http://{args.host}:{args.port} ...")
        app.run(host=args.host, port=args.port, debug=False)
