# Mini Language Translator

Small project that provides English ↔ Regional language translation using Hugging Face MarianMT models.

Features
- CLI mode
- Simple Flask web interface

Quick start (Windows PowerShell)

```pwsh
# create venv and activate
python -m venv venv
venv\Scripts\Activate.ps1

# install deps
pip install -r requirements.txt

# run app interactively (choose mode when prompted)
python translator_app.py

# or run non-interactive translate
python translator_app.py --mode translate --language hindi --text "Hello world"

# run web app (host 0.0.0.0, port 5000)
python translator_app.py --mode web --host 0.0.0.0 --port 5000
```

Notes
- Models download on first translation call and can be large.
- To change language, edit `TARGET_LANGUAGE` in `translator_app.py`.

Docker
------
Build and run with Docker (downloads models on first translation request):

```pwsh
docker build -t mini-translator .
docker run -p 5000:5000 mini-translator
```
