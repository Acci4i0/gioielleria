# Mockup Fochesato (stile e movimenti di claudetype.com)

Sito statico di prova: niente Shopify, niente checkout. Carrello e newsletter sono simulati.

Rigenerare:
```bash
python3 build.py
```
Vederlo (poi apri http://localhost:8765):
```bash
python3 -m http.server 8765
```

- `templates/` pagine · `assets/css/fm.css` stile e tempi · `assets/js/fm.js` movimenti
- `tools/scrape.py` prodotti dal sito pubblico · `tools/foto.py` foto · `tools/logo.py` logo vettoriale
- `assets/img/CREDITI.md` provenienza delle foto d'atmosfera

- Le pagine `.html` sono generate da `build.py` (serve `pip install jinja2`): si modificano i `templates/`, non le pagine.
