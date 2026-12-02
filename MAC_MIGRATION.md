# MacBook Pro M5 (Apple Silicon ARM64) Migration Guide

## 1. Project Description
GB_translator — Image OCR, XML reconstruction & Tamil poster/document translation pipeline (`translator.py`, `reconstructor.py`, `xml2img.py`, `server.py`).

## 2. Supported Operating Systems
macOS (Apple Silicon ARM64), Linux.

## 3. Python Version
Python 3.10–3.12

## 4. Node.js Version
Not required.

## 5. Dependencies
Python standard/image/OCR/OpenAI packages (inspect imports in `translator.py`, `reconstructor.py`, `xml2img.py`, `server.py`; `requirements.txt` in repo is currently empty). Includes `Noto_Sans_Tamil/` fonts.

## 6. Installation Commands
```bash
python3 -m venv .venv && source .venv/bin/activate
# Install OpenAI, Pillow, lxml/xml, Flask/FastAPI as imported
```

## 7. Environment Configuration
Set `OPENAI_API_KEY` in local environment / `.env` (never committed).

## 8. Database Setup
File-based (`input_images/`, XML outputs).

## 9. Docker Requirements
Not required.

## 10. Hardware Requirements
Standard CPU; system font rendering (macOS CoreText / Pillow).

## 11. Model Download Instructions
Cloud LLM/Vision APIs + local `Noto_Sans_Tamil` TTFs.

## 12. Execution Commands
```bash
python3 server.py
```

## 13. Testing Commands
```bash
python3 check_header.py
```

## 14. Known Migration Limitations
Populate `requirements.txt` on first Mac run via `pipreqs` or manual inspection; verify Pillow FreeType/HarfBuzz (`raqm`) support via `brew install libraqm` for accurate Tamil glyph shaping.
