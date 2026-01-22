# # """
# # image_to_xml_with_openai.py
# # End-to-end pipeline:
# #  - local image analysis and precise crops (Pillow)
# #  - optional color sampling & region heuristics
# #  - send crops / full image to OpenAI vision model for OCR + structured JSON extraction
# #  - assemble final XML with embedded base64 assets and structured layout
# # """

# # import os
# # import io
# # import base64
# # import json
# # from PIL import Image
# # import requests
# # import xml.etree.ElementTree as ET
# # from xml.dom import minidom
# # import re

# # # ---------------------------------------------------------------------
# # # ---------------------- CONFIG + DYNAMIC OUTPUT -----------------------
# # # ---------------------------------------------------------------------

# # OPENAI_API_KEY = os.getenv("OPENAI_API_KEY")
# # OPENAI_MODEL = "gpt-4o-mini"

# # INPUT_IMAGE_PATH = r"D:\GB_translator\input_images\img2.jpg"
# # OUTPUT_DIR = r"D:\GB_translator\output_docs"

# # # Ensure directory exists
# # os.makedirs(OUTPUT_DIR, exist_ok=True)

# # # Generate dynamic output filename
# # base_name = os.path.splitext(os.path.basename(INPUT_IMAGE_PATH))[0]
# # OUTPUT_XML_PATH = os.path.join(OUTPUT_DIR, f"{base_name}.xml")

# # counter = 1
# # while os.path.exists(OUTPUT_XML_PATH):
# #     OUTPUT_XML_PATH = os.path.join(OUTPUT_DIR, f"{base_name}_{counter}.xml")
# #     counter += 1

# # # ---------------------------------------------------------------------
# # # ---------------------- XML HELPERS ----------------------------------
# # # ---------------------------------------------------------------------

# # def prettify(elem):
# #     rough = ET.tostring(elem, "utf-8")
# #     reparsed = minidom.parseString(rough)
# #     return reparsed.toprettyxml(indent="  ")

# # def image_to_data_uri(pil_img, fmt="PNG"):
# #     buf = io.BytesIO()
# #     pil_img.save(buf, format=fmt)
# #     b64 = base64.b64encode(buf.getvalue()).decode("ascii")
# #     return f"data:image/{fmt.lower()};base64,{b64}"

# # # ---------------------------------------------------------------------
# # # ---------------------- LOAD IMAGE + REGIONS --------------------------
# # # ---------------------------------------------------------------------

# # img = Image.open(INPUT_IMAGE_PATH).convert("RGBA")
# # W, H = img.size
# # print(f"Loaded {INPUT_IMAGE_PATH} — size: {W}x{H}")

# # regions = {
# #     "full": (0, 0, W, H),
# #     "logo_top_left": (int(0.02*W), int(0.02*H), int(0.16*W), int(0.22*H)),
# #     "header_text": (int(0.17*W), int(0.04*H), int(0.90*W), int(0.22*H)),
# #     "date_block": (int(0.36*W), int(0.24*H), int(0.66*W), int(0.50*H)),
# #     "speaker_area": (int(0.66*W), int(0.22*H), int(0.98*W), int(0.76*H)),
# #     "left_question": (int(0.02*W), int(0.20*H), int(0.36*W), int(0.52*H)),
# #     "bottom_banner": (int(0.10*W), int(0.74*H), int(0.95*W), int(0.92*H)),
# #     "decor_topright": (int(0.78*W), 0, W, int(0.18*H))
# # }

# # assets = {}
# # for rid, (x1, y1, x2, y2) in regions.items():
# #     crop = img.crop((x1, y1, x2, y2))
# #     assets[rid] = {
# #         "bbox": [x1, y1, x2, y2],
# #         "w": x2 - x1,
# #         "h": y2 - y1,
# #         "pil": crop,
# #         "data_uri": image_to_data_uri(crop)
# #     }

# # # ---------------------------------------------------------------------
# # # ---------------------- COLOR SAMPLE EXTRACTION ------------------------
# # # ---------------------------------------------------------------------

# # sample_points = [
# #     (int(W*0.50), int(H*0.12)),
# #     (int(W*0.30), int(H*0.10)),
# #     (int(W*0.44), int(H*0.33)),
# #     (int(W*0.20), int(H*0.32)),
# #     (int(W*0.55), int(H*0.78))
# # ]

# # def rgb_hex_at(x, y):
# #     r, g, b, a = img.getpixel((x, y))
# #     return f"#{r:02x}{g:02x}{b:02x}"

# # color_samples = {f"sample_{i}": rgb_hex_at(sx, sy) for i, (sx, sy) in enumerate(sample_points)}

# # # ---------------------------------------------------------------------
# # # ---------------------- OPENAI MESSAGE FORMAT -------------------------
# # # ---------------------------------------------------------------------

# # system_msg = {
# #     "role": "system",
# #     "content": [
# #         {
# #             "type": "text",
# #             "text":
# #                 "Return ONLY a JSON array inside ```json ... ```. Do not return XML or explanations."
# #         }
# #     ]
# # }

# # user_content = [
# #     {
# #         "type": "text",
# #         "text":
# #             "OCR all provided poster crops. For each region return: id, bbox (x,y,w,h), "
# #             "verbatim text, language, guessed font, color guess, font_size_guess, confidence. "
# #             "Respond ONLY with a JSON array inside ```json```."
# #     }
# # ]

# # for rid, ad in assets.items():
# #     user_content.append({
# #         "type": "image_url",
# #         "image_url": { "url": ad["data_uri"] }
# #     })

# # messages = [system_msg, {"role": "user", "content": user_content}]

# # # ---------------------------------------------------------------------
# # # ---------------------- SEND OPENAI REQUEST ---------------------------
# # # ---------------------------------------------------------------------

# # print("Sending request to OpenAI...")

# # resp = requests.post(
# #     "https://api.openai.com/v1/chat/completions",
# #     headers={"Authorization": f"Bearer {OPENAI_API_KEY}",
# #              "Content-Type": "application/json"},
# #     json={"model": OPENAI_MODEL, "messages": messages, "temperature": 0}
# # )

# # if resp.status_code != 200:
# #     print("OpenAI API error:", resp.status_code, resp.text)
# #     raise SystemExit(1)

# # assistant_text = resp.json()["choices"][0]["message"]["content"]

# # print("\n===== RAW MODEL OUTPUT =====\n")
# # print(assistant_text)
# # print("\n===== END RAW OUTPUT =====\n")

# # # ---------------------------------------------------------------------
# # # ---------------------- SAFE JSON EXTRACTION --------------------------
# # # ---------------------------------------------------------------------

# # raw = assistant_text.strip()

# # match = re.search(r"```json(.*?)```", raw, re.DOTALL)
# # if not match:
# #     print("❌ Model did not return JSON block")
# #     print(raw)
# #     raise SystemExit(1)

# # json_block = match.group(1).strip()
# # extracted = json.loads(json_block)

# # # ---------------------------------------------------------------------
# # # ---------------------- BUILD XML OUTPUT ------------------------------
# # # ---------------------------------------------------------------------

# # root = ET.Element("poster", width=str(W), height=str(H), units="px")

# # assets_el = ET.SubElement(root, "assets")

# # # Full poster asset
# # full_asset = ET.SubElement(
# #     assets_el, "asset",
# #     id="full_poster", type="image",
# #     format="png", width=str(W), height=str(H)
# # )
# # full_asset.text = image_to_data_uri(img)

# # # Region assets
# # for rid, ad in assets.items():
# #     el = ET.SubElement(
# #         assets_el, "asset",
# #         id=rid, type="image", format="png",
# #         x=str(ad["bbox"][0]), y=str(ad["bbox"][1]),
# #         width=str(ad["w"]), height=str(ad["h"])
# #     )
# #     el.text = ad["data_uri"]

# # layout = ET.SubElement(root, "layout")
# # ET.SubElement(layout, "canvas", background="#ffffff")
# # ET.SubElement(layout, "layer", id="background", type="image",
# #               asset="full_poster", x="0", y="0", width=str(W), height=str(H))

# # # Region mapping
# # for rid, ad in assets.items():
# #     ET.SubElement(layout, "region",
# #                   id=rid,
# #                   x=str(ad["bbox"][0]),
# #                   y=str(ad["bbox"][1]),
# #                   width=str(ad["w"]),
# #                   height=str(ad["h"]))

# # # Colors
# # styles = ET.SubElement(root, "styles")
# # for cid, hexcode in color_samples.items():
# #     ET.SubElement(styles, "color", id=cid).text = hexcode

# # # OCR Blocks
# # blocks_el = ET.SubElement(root, "text_blocks_from_model")

# # # extracted may be list or dict
# # if isinstance(extracted, list):
# #     blocks = extracted
# # elif isinstance(extracted, dict):
# #     blocks = extracted.get("regions") or extracted.get("blocks") or extracted.get("text_blocks") or []
# # else:
# #     blocks = []

# # for b in blocks:
# #     b_el = ET.SubElement(blocks_el, "block", id=str(b.get("id", "")))
# #     for k, v in b.items():
# #         ET.SubElement(b_el, k).text = str(v)

# # # Save file
# # pretty = prettify(root)
# # with open(OUTPUT_XML_PATH, "w", encoding="utf-8") as f:
# #     f.write(pretty)

# # print("Saved final XML to:", OUTPUT_XML_PATH)






















































# """
# image_to_xml_and_translation.py

# Combined Pipeline:
#  1. OpenAI GPT-4o-mini → OCR → Structured JSON → Poster XML
#  2. Gemini 2.5 Pro → OCR + Translation → Translation XML

# Reason for approach:
#  - OpenAI GPT-4o-mini gives extremely consistent JSON with OCR.
#  - Gemini 2.5 Pro gives the best Tamil → English translation quality.
#  - Combining both gives highest accuracy for Indian-language posters.
# """

# # ---------------------------------------------------------------------
# # ---------------------- IMPORTS --------------------------------------
# # ---------------------------------------------------------------------

import os
import io
import re
import json
import base64
import requests
from PIL import Image
import xml.etree.ElementTree as ET
from xml.dom import minidom
import google.generativeai as genai
try:
    from reconstructor import reconstruct_poster
except ImportError:
    reconstruct_poster = None

# ---------------------------------------------------------------------
# ---------------------- CONFIG ---------------------------------------
# ---------------------------------------------------------------------

# Load API keys from environment variables.
# Safer than hardcoding. Required by both APIs.
OPENAI_API_KEY = os.getenv("OPENAI_API_KEY")
GOOGLE_API_KEY = os.getenv("GOOGLE_API_KEY")

# OpenAI OCR model — cheaper + very high accuracy for structured JSON.
OPENAI_MODEL = "gpt-4o-mini"

# Gemini is better for Tamil translation.
genai.configure(api_key=GOOGLE_API_KEY)

# Input image + output directory
# Input image + output directory
INPUT_IMAGE_PATH = os.getenv("INPUT_IMAGE_PATH", r"D:\GB_translator\input_images\test_data.jpg")
OUTPUT_DIR = r"D:\GB_translator\output_docs"
os.makedirs(OUTPUT_DIR, exist_ok=True)

# Auto-increment output filenames to avoid overwriting
base_name = os.path.splitext(os.path.basename(INPUT_IMAGE_PATH))[0]
OUTPUT_XML_PATH = os.path.join(OUTPUT_DIR, f"{base_name}.xml")
OUTPUT_TRANSLATION_XML_PATH = os.path.join(OUTPUT_DIR, f"{base_name}_translation.xml")

counter = 1
while os.path.exists(OUTPUT_XML_PATH):
    OUTPUT_XML_PATH = os.path.join(OUTPUT_DIR, f"{base_name}_{counter}.xml")
    OUTPUT_TRANSLATION_XML_PATH = os.path.join(OUTPUT_DIR, f"{base_name}_{counter}_translation.xml")
    counter += 1

# ---------------------------------------------------------------------
# ---------------------- SMALL HELPERS --------------------------------
# ---------------------------------------------------------------------

def prettify(elem):
    """Convert XML tree → pretty formatted text."""
    rough = ET.tostring(elem, "utf-8")
    reparsed = minidom.parseString(rough)
    return reparsed.toprettyxml(indent="  ")

def image_to_data_uri(pil_img, fmt="PNG"):
    """Convert PIL image to Base64 data URI for OpenAI API."""
    buf = io.BytesIO()
    pil_img.save(buf, format=fmt)
    b64 = base64.b64encode(buf.getvalue()).decode()
    return f"data:image/{fmt.lower()};base64,{b64}"

# ---------------------------------------------------------------------
# ---------------------- LOAD IMAGE + REGIONS --------------------------
# ---------------------------------------------------------------------

# Load full poster image
img = Image.open(INPUT_IMAGE_PATH).convert("RGBA")
W, H = img.size
print(f"Loaded {INPUT_IMAGE_PATH} — size: {W}x{H}")

# We only pass the full image to OpenAI OCR
regions = {
    "full": (0, 0, W, H),
}

assets = {}
for rid, (x1, y1, x2, y2) in regions.items():
    crop = img.crop((x1, y1, x2, y2))  # cropping (but here same as full)
    assets[rid] = {
        "bbox": [x1, y1, x2, y2],
        "w": x2 - x1,
        "h": y2 - y1,
        "pil": crop,
        "data_uri": image_to_data_uri(crop)  # required for GPT-4o-mini OCR
    }

# ---------------------------------------------------------------------
# ---------------------- OPENAI OCR REQUEST ----------------------------
# ---------------------------------------------------------------------

"""
Why OpenAI OCR?

GPT-4o-mini produces:
 - Highly structured JSON
 - Stable bounding boxes
 - Clean separation of text blocks

Gemini's OCR is good but less structured for bounding box extraction.
"""

system_msg = {
    "role": "system",
    "content": [
        {
            "type": "text",
            "text": "Return ONLY a JSON array inside ```json ... ```"
        }
    ]
}

user_content = [
    {
        "type": "text",
        "text": "OCR the provided image and return: id, bbox, text, language, confidence."
    }
]

# Attach the image to message
for rid, ad in assets.items():
    user_content.append({
        "type": "image_url",
        "image_url": {"url": ad["data_uri"]}
    })

messages = [system_msg, {"role": "user", "content": user_content}]

print("Sending OCR request to OpenAI...")

resp = requests.post(
    "https://api.openai.com/v1/chat/completions",
    headers={
        "Authorization": f"Bearer {OPENAI_API_KEY}",
        "Content-Type": "application/json"
    },
    json={"model": OPENAI_MODEL, "messages": messages, "temperature": 0}
)

if resp.status_code != 200:
    print("❌ OpenAI error:", resp.status_code, resp.text)
    raise SystemExit()

assistant_text = resp.json()["choices"][0]["message"]["content"]

# Extract JSON cleanly
match = re.search(r"```json(.*?)```", assistant_text, re.DOTALL)
if not match:
    print("❌ OpenAI did not return JSON")
    raise SystemExit()

extracted = json.loads(match.group(1).strip())

# ---------------------------------------------------------------------
# ---------------------- BUILD POSTER XML ------------------------------
# ---------------------------------------------------------------------

root = ET.Element("poster", width=str(W), height=str(H))

assets_el = ET.SubElement(root, "assets")

full_asset = ET.SubElement(
    assets_el, "asset",
    id="full_poster", type="image",
    format="png", width=str(W), height=str(H)
)
full_asset.text = image_to_data_uri(img)

# Store OCR text blocks inside XML
blocks_el = ET.SubElement(root, "text_blocks_from_model")

for b in extracted:
    b_el = ET.SubElement(blocks_el, "block", id=str(b.get("id", "")))
    for k, v in b.items():
        ET.SubElement(b_el, k).text = str(v)

xml_text = prettify(root)

with open(OUTPUT_XML_PATH, "w", encoding="utf-8") as f:
    f.write(xml_text)

print("✅ Saved OpenAI OCR XML →", OUTPUT_XML_PATH)

# ---------------------------------------------------------------------
# ---------------------- GEMINI TAMIL → ENGLISH ------------------------
# ---------------------------------------------------------------------


print("\n⏳ Running Gemini Tamil → English translation...")

translation_prompt = """
Extract ALL Tamil text (and any English text) from the image.
Translate everything into English.

RETURN ONLY this XML format:

<document>
  <source_texts>
    <text>...</text>
  </source_texts>
  <translated_texts>
    <text>...</text>
  </translated_texts>
</document>
"""

# Gemini 2.5 Pro model
gemini_model = genai.GenerativeModel("models/gemini-2.5-pro")

response = gemini_model.generate_content(
    [translation_prompt, img],  # Gemini sees prompt + image
    generation_config=genai.types.GenerationConfig(
        temperature=0.0,
        max_output_tokens=4096
    )
)

xml_output = response.text.strip()

with open(OUTPUT_TRANSLATION_XML_PATH, "w", encoding="utf-8") as f:
    f.write(xml_output)

print("✅ Saved Gemini translation XML →", OUTPUT_TRANSLATION_XML_PATH)

# ---------------------------------------------------------------------
# ---------------------- GEMINI IMAGE RECONSTRUCTION -------------------
# ---------------------------------------------------------------------
if reconstruct_poster:
    print("\n🎨 Reconstructing image with Gemini...")
    reconstructed_path = os.path.join(OUTPUT_DIR, f"{base_name}_reconstructed.png")
    reconstruct_poster(OUTPUT_TRANSLATION_XML_PATH, reconstructed_path)
else:
    print("\n⚠️ Reconstructor module not imported.")

print("\n🎉 Done!")









































































































# #!/usr/bin/env python3
# """
# poster_pipeline.py

# Single-file pipeline:
#   1) Extract full poster XML from an image (background base64 + text_blocks) using OpenAI OCR (gpt-4o-mini)
#      - fallback to local OCR (easyocr/pytesseract) if OpenAI fails
#   2) Bulk-translate Tamil text → English using Gemini
#   3) Save raw XML and english XML
#   4) Reconstruct poster PNG from english XML (draw text over decoded background)

# Usage:
#   - Put API keys in a .env file:
#       OPENAI_API_KEY=...
#       GEMINI_API_KEY=... OR GOOGLE_API_KEY=...
#   - Update INPUT_IMAGE, OUTPUT_DIR, DEFAULT_FONT paths as needed
#   - Optional: pass --use-existing-xml to skip step 1 and use an existing XML file at UPLOADED_XML_FALLBACK
# """
# import os
# import sys
# import io
# import re
# import json
# import time
# import base64
# import logging
# from typing import Tuple, List

# from dotenv import load_dotenv
# load_dotenv()

# # OpenAI imports
# try:
#     from openai import OpenAI
# except Exception:
#     OpenAI = None

# # Gemini import
# try:
#     import google.generativeai as gen
# except Exception:
#     gen = None

# # Local OCR / imaging
# try:
#     import easyocr
# except Exception:
#     easyocr = None
# try:
#     import pytesseract
# except Exception:
#     pytesseract = None

# from PIL import Image, ImageDraw, ImageFont
# import xml.etree.ElementTree as ET
# from xml.dom import minidom

# # ---------------- CONFIG ----------------
# INPUT_IMAGE = r"D:\GB_translator\input_images\test_data.jpg"
# OUTPUT_DIR = os.environ.get("OUTPUT_DIR") or "./output_poster"
# os.makedirs(OUTPUT_DIR, exist_ok=True)

# RAW_XML = os.path.join(OUTPUT_DIR, "raw_poster.xml")
# ENGLISH_XML = os.path.join(OUTPUT_DIR, "english_poster.xml")
# RECONSTRUCTED_IMG = os.path.join(OUTPUT_DIR, "reconstructed_poster.png")
# DEBUG_JSON = os.path.join(OUTPUT_DIR, "pipeline_debug.json")

# # fallback: if user uploaded xml in session, path available in conversation
# # Developer note: this path came from the conversation uploads
# UPLOADED_XML_FALLBACK = "/mnt/data/poster_english.xml"

# # Models
# OPENAI_MODEL = "gpt-4o-mini"
# OPENAI_MAX_TOKENS = 14000  # safe value for completion tokens for gpt-4o-mini
# GPT_XML_MODEL = "gpt-5-mini"  # if you use chunk->xml (not used in this script)
# GEMINI_PRIMARY = "gemini-2.0-flash"
# GEMINI_FALLBACK = "gemini-2.5-pro"

# # Font fallback
# DEFAULT_FONT = os.environ.get("DEFAULT_FONT") or r"C:\Windows\Fonts\arial.ttf"

# # Logging
# logging.basicConfig(level=logging.INFO, format="%(asctime)s %(levelname)s: %(message)s")

# # API keys / clients
# OPENAI_KEY = os.getenv("OPENAI_API_KEY")
# GEMINI_KEY = os.getenv("GEMINI_API_KEY") or os.getenv("GOOGLE_API_KEY")

# openai_client = None
# if OPENAI_KEY and OpenAI is not None:
#     openai_client = OpenAI(api_key=OPENAI_KEY)
# else:
#     logging.info("OpenAI client not configured - OpenAI OCR will be skipped (will fallback to local OCR).")

# if GEMINI_KEY and gen is not None:
#     gen.configure(api_key=GEMINI_KEY)
# else:
#     if GEMINI_KEY is None:
#         logging.warning("Gemini key not found; translation via Gemini will be skipped (texts will remain unchanged).")
#     else:
#         logging.warning("google.generativeai module not available; Gemini translation will be skipped.")


# # ---------------- Utilities ----------------
# def prettify_xml(elem_or_str) -> str:
#     try:
#         if isinstance(elem_or_str, ET.Element):
#             root = elem_or_str
#         else:
#             root = ET.fromstring(elem_or_str)
#         return minidom.parseString(ET.tostring(root, encoding="utf-8")).toprettyxml(indent="  ")
#     except Exception:
#         return elem_or_str if isinstance(elem_or_str, str) else ET.tostring(elem_or_str, encoding="unicode")


# def safe_base64_decode(b64: str) -> bytes:
#     """Decode base64 with padding fix and ignore whitespace."""
#     if not b64:
#         return b""
#     s = re.sub(r"\s+", "", b64)
#     # fix padding
#     padding = (-len(s)) % 4
#     if padding:
#         s += "=" * padding
#     try:
#         return base64.b64decode(s)
#     except Exception as e:
#         logging.warning("Base64 decode failed even after padding fix: %s", e)
#         raise


# def encode_image_base64(img_path: str) -> str:
#     with open(img_path, "rb") as f:
#         return base64.b64encode(f.read()).decode("utf-8")


# def ensure_xml_root(xml_text: str, root_tag="poster") -> str:
#     if not xml_text:
#         return f"<{root_tag}></{root_tag}>"
#     try:
#         ET.fromstring(xml_text)
#         return xml_text
#     except Exception:
#         wrapped = f"<{root_tag}>\n{xml_text}\n</{root_tag}>"
#         try:
#             ET.fromstring(wrapped)
#             return wrapped
#         except Exception:
#             safe = re.sub(r"[^\x09\x0A\x0D\x20-\uFFFF]", "", xml_text)
#             return f"<{root_tag}>{safe}</{root_tag}>"


# # ---------------- OpenAI OCR (image -> full poster XML) ----------------
# def build_ocr_prompt() -> str:
#     # This prompt follows your requested structure: include background base64 and all text_blocks
#     return """
# You are an OCR + layout extractor. Given a poster image, return ONLY XML with root <poster>.
# Include:
#  - <background><image format="png">BASE64_PNG_HERE</image></background>
#  - One or more <text_block> elements with children:
#     <text>...</text>
#     <x>left_px</x>
#     <y>top_px</y>
#     <width>px</width>
#     <height>px</height>
#     <font_size>estimated_px</font_size>
#     <font_color>#RRGGBB</font_color>
#     <font_weight>regular|bold</font_weight>
# Return XML only. Detect Tamil and English text, DO NOT translate.
# Coordinates must be pixel integers relative to the top-left of the image.
# Example:
# <poster>
#   <background><image format="png">BASE64...</image></background>
#   <text_block><text>தமிழ்</text><x>100</x><y>50</y>... </text_block>
#   ...
# </poster>
# """

# def openai_extract_full_xml(image_path: str) -> Tuple[str, dict]:
#     """
#     Ask OpenAI to produce a full poster XML (background base64 + text blocks).
#     Returns (xml_string, debug_info).
#     """
#     debug = {"method": "openai", "ok": False, "error": None}
#     if openai_client is None:
#         debug["error"] = "openai client not configured"
#         return "", debug

#     # read image and create data url
#     img_b64 = encode_image_base64(image_path)
#     data_url = f"data:image/png;base64,{img_b64}"

#     prompt = build_ocr_prompt()
#     # Compose messages: short system + user with image object
#     messages = [
#         {"role": "system", "content": "You are an OCR agent that returns strictly XML."},
#         {"role": "user", "content": [
#             {"type": "text", "text": prompt},
#             {"type": "image_url", "image_url": {"url": data_url}}
#         ]}
#     ]

#     try:
#         logging.info("Calling OpenAI OCR (model=%s)...", OPENAI_MODEL)
#         # Keep max_tokens safe
#         resp = openai_client.chat.completions.create(
#             model=OPENAI_MODEL,
#             messages=messages,
#             max_tokens=min(OPENAI_MAX_TOKENS, OPENAI_MAX_TOKENS),
#             temperature=0.0
#         )
#         raw = resp.choices[0].message.content
#         if not raw:
#             raise RuntimeError("OpenAI returned empty content")
#         # strip fences and extract first XML block
#         xml = re.sub(r"^```(?:xml)?\s*", "", raw).rstrip("` \n\r")
#         m = re.search(r"(<\w+>[\s\S]*<\/\w+>)", xml)
#         xml_block = m.group(1) if m else xml
#         xml_block = ensure_xml_root(xml_block, "poster")
#         debug["ok"] = True
#         debug["raw_len"] = len(raw)
#         return xml_block, debug
#     except Exception as e:
#         debug["error"] = str(e)
#         logging.warning("OpenAI OCR failed: %s", e)
#         return "", debug


# # ---------------- Local OCR fallback ----------------
# def local_extract_full_xml(image_path: str) -> Tuple[str, dict]:
#     """
#     Build XML from local OCR (easyocr or pytesseract).
#     Returns (xml_string, debug)
#     """
#     debug = {"method": "local", "used": None, "blocks": 0, "errors": []}
#     blocks = []
#     # try easyocr
#     try:
#         if easyocr is not None:
#             reader = easyocr.Reader(['ta', 'en'], gpu=False)
#             res = reader.readtext(image_path, detail=1)  # (bbox, text, conf)
#             for bbox, text, conf in res:
#                 xs = [int(round(p[0])) for p in bbox]
#                 ys = [int(round(p[1])) for p in bbox]
#                 x = min(xs); y = min(ys); w = max(xs) - x; h = max(ys) - y
#                 blocks.append({
#                     "text": text, "x": x, "y": y, "width": w, "height": h,
#                     "font_size": max(10, int(h * 0.6)),
#                     "font_color": "#000000", "font_weight": "regular",
#                     "conf": float(conf or 0.0)
#                 })
#             debug["used"] = "easyocr"
#     except Exception as e:
#         debug["errors"].append(f"easyocr:{e}")

#     # fallback pytesseract if no blocks
#     if not blocks:
#         try:
#             if pytesseract is not None:
#                 from PIL import Image as PILImage
#                 img = PILImage.open(image_path).convert("RGB")
#                 data = pytesseract.image_to_data(img, output_type=pytesseract.Output.DICT, lang='eng+tam')
#                 n = len(data['level'])
#                 for i in range(n):
#                     t = (data['text'][i] or "").strip()
#                     if not t:
#                         continue
#                     x = int(data['left'][i]); y = int(data['top'][i]); w = int(data['width'][i]); h = int(data['height'][i])
#                     try:
#                         conf = float(data['conf'][i])
#                     except Exception:
#                         conf = 0.0
#                     blocks.append({
#                         "text": t, "x": x, "y": y, "width": w, "height": h,
#                         "font_size": max(10, int(h * 0.6)),
#                         "font_color": "#000000", "font_weight": "regular",
#                         "conf": conf
#                     })
#                 debug["used"] = "pytesseract"
#         except Exception as e:
#             debug["errors"].append(f"pytesseract:{e}")

#     # Build XML
#     root = ET.Element("poster")
#     # background
#     bg = ET.SubElement(root, "background")
#     img_el = ET.SubElement(bg, "image", format="png")
#     img_el.text = encode_image_base64(image_path)

#     for b in blocks:
#         tb = ET.SubElement(root, "text_block")
#         ET.SubElement(tb, "text").text = b["text"]
#         ET.SubElement(tb, "x").text = str(b["x"])
#         ET.SubElement(tb, "y").text = str(b["y"])
#         ET.SubElement(tb, "width").text = str(b["width"])
#         ET.SubElement(tb, "height").text = str(b["height"])
#         ET.SubElement(tb, "font_size").text = str(b["font_size"])
#         ET.SubElement(tb, "font_color").text = b["font_color"]
#         ET.SubElement(tb, "font_weight").text = b["font_weight"]
#         ET.SubElement(tb, "confidence").text = str(b.get("conf", 0.0))
#     debug["blocks"] = len(blocks)
#     xmlstr = prettify_xml(root)
#     return xmlstr, debug


# # ---------------- Gemini bulk translation ----------------
# def gemini_bulk_translate(tamil_list: List[str]) -> List[str]:
#     if not tamil_list:
#         return []
#     if gen is None:
#         logging.warning("Gemini not configured - returning original list.")
#         return tamil_list

#     prompt = "Translate the following Tamil strings to English and return ONLY a JSON array of strings:\n\n" + json.dumps(tamil_list, ensure_ascii=False)
#     for model_name in (GEMINI_PRIMARY, GEMINI_FALLBACK):
#         try:
#             logging.info("Calling Gemini model %s for %d items", model_name, len(tamil_list))
#             model = gen.GenerativeModel(model_name)
#             out = model.generate_content(prompt)
#             txt = out.text.strip().replace("```json","").replace("```","").strip()
#             arr = json.loads(txt)
#             if isinstance(arr, list):
#                 return arr
#         except Exception as e:
#             logging.warning("Gemini model %s failed: %s", model_name, e)
#             time.sleep(0.5)
#     logging.error("Gemini translation failed - returning original text list")
#     return tamil_list


# # ---------------- Translate XML node texts ----------------
# def translate_xml_texts(xml_string: str) -> Tuple[str, dict]:
#     """
#     Find Tamil text nodes in <text> elements and translate them via Gemini.
#     Returns translated xml + debug info
#     """
#     debug = {"found_tamil": 0, "translated": 0, "errors": []}
#     try:
#         root = ET.fromstring(ensure_xml_root(xml_string, "poster"))
#     except Exception as e:
#         debug["errors"].append(str(e))
#         return xml_string, debug

#     tamil_texts = []
#     nodes = []
#     for tb in root.findall(".//text_block"):
#         tnode = tb.find("text")
#         if tnode is None:
#             continue
#         txt = (tnode.text or "").strip()
#         if re.search(r"[\u0B80-\u0BFF]", txt):  # Tamil
#             tamil_texts.append(txt)
#             nodes.append(tnode)
#     debug["found_tamil"] = len(tamil_texts)
#     if not tamil_texts:
#         return ET.tostring(root, encoding="unicode"), debug

#     translated = gemini_bulk_translate(tamil_texts)
#     for node, t in zip(nodes, translated):
#         node.text = t
#     debug["translated"] = len(translated)
#     return ET.tostring(root, encoding="unicode"), debug


# # ---------------- Reconstruct image from XML ----------------
# def xml_to_image(xml_path: str, out_path: str, font_path: str = DEFAULT_FONT):
#     tree = ET.parse(xml_path)
#     root = tree.getroot()

#     bg_node = root.find("./background/image")
#     if bg_node is None or not (bg_node.text and bg_node.text.strip()):
#         raise RuntimeError("No background image found in XML")

#     try:
#         img_bytes = safe_base64_decode(bg_node.text)
#         img = Image.open(io.BytesIO(img_bytes)).convert("RGBA")
#     except Exception as e:
#         raise RuntimeError(f"Background decode failed: {e}")

#     draw = ImageDraw.Draw(img)

#     for tb in root.findall("text_block"):
#         text = (tb.find("text").text or "")
#         try:
#             x = int(float(tb.find("x").text or 0))
#             y = int(float(tb.find("y").text or 0))
#         except Exception:
#             x, y = 0, 0
#         try:
#             fs = int(float(tb.find("font_size").text or 20))
#         except Exception:
#             fs = 20
#         color = (tb.find("font_color").text or "#000000").strip()
#         # ensure color is #RRGGBB
#         if not re.match(r"^#([0-9a-fA-F]{6})$", color):
#             color = "#000000"
#         try:
#             font = ImageFont.truetype(font_path, fs)
#         except Exception:
#             font = ImageFont.load_default()
#         # Draw text; try a small shadow for readability
#         draw.text((x+1, y+1), text, fill="#000000", font=font)
#         draw.text((x, y), text, fill=color, font=font)

#     img.save(out_path)
#     logging.info("Reconstructed image saved: %s", out_path)
#     return out_path


# # ---------------- Main orchestration ----------------
# def run_pipeline(input_image: str, use_existing_xml: bool = False, existing_xml_path: str = ""):
#     debug = {"start_time": time.time(), "steps": {}}
#     raw_xml = ""
#     raw_info = {}

#     # Step 0: if user asked to use an existing xml (e.g. you uploaded poster_english.xml)
#     if use_existing_xml and existing_xml_path and os.path.exists(existing_xml_path):
#         logging.info("Using existing XML: %s", existing_xml_path)
#         with open(existing_xml_path, "r", encoding="utf-8") as f:
#             raw_xml = f.read()
#         raw_info = {"used_existing_xml": True, "path": existing_xml_path}
#     else:
#         # Step 1: try OpenAI OCR
#         if openai_client:
#             raw_xml, openai_debug = openai_extract_full_xml(input_image)
#             debug["steps"]["openai_ocr"] = openai_debug
#         else:
#             raw_xml = ""
#             debug["steps"]["openai_ocr"] = {"skipped": True}

#         # Step 2: fallback to local OCR if openai didn't produce valid xml
#         if not raw_xml or len(raw_xml.strip()) < 20:
#             local_xml, local_debug = local_extract_full_xml(input_image)
#             debug["steps"]["local_ocr"] = local_debug
#             raw_xml = local_xml
#             raw_info = local_debug
#         else:
#             raw_info = debug["steps"]["openai_ocr"]

#     # sanitize / ensure root
#     raw_xml = ensure_xml_root(raw_xml, "poster")
#     with open(RAW_XML, "w", encoding="utf-8") as f:
#         f.write(prettify_xml_string(raw_xml))
#     debug["raw_saved"] = RAW_XML

#     # Step 3: translate Tamil -> English using Gemini
#     english_xml, trans_info = translate_and_save(raw_xml)
#     debug["translation"] = trans_info
#     with open(ENGLISH_XML, "w", encoding="utf-8") as f:
#         f.write(prettify_xml_string(english_xml))
#     debug["english_saved"] = ENGLISH_XML

#     # Step 4: reconstruct image
#     try:
#         out_img = xml_to_image(ENGLISH_XML, RECONSTRUCTED_IMG)
#         debug["reconstructed_image"] = out_img
#     except Exception as e:
#         debug["reconstruct_error"] = str(e)
#         logging.exception("Reconstruction failed: %s", e)

#     # Save debug
#     debug["duration_s"] = time.time() - debug["start_time"]
#     with open(DEBUG_JSON, "w", encoding="utf-8") as f:
#         json.dump(debug, f, indent=2, ensure_ascii=False)

#     return debug


# # Small helper wrappers to avoid repetition
# def prettify_xml_string(xml_text: str) -> str:
#     try:
#         root = ET.fromstring(xml_text)
#         return minidom.parseString(ET.tostring(root, encoding="utf-8")).toprettyxml(indent="  ")
#     except Exception:
#         return xml_text

# def translate_and_save(xml_text: str) -> Tuple[str, dict]:
#     translated_xml, trans_info = translate_xml_texts(xml_text)
#     return translated_xml, trans_info


# # ---------------- CLI ----------------
# if __name__ == "__main__":
#     import argparse
#     p = argparse.ArgumentParser()
#     p.add_argument("--image", "-i", default=INPUT_IMAGE, help="Input poster image path")
#     p.add_argument("--outdir", "-o", default=OUTPUT_DIR, help="Output directory")
#     p.add_argument("--use-existing-xml", action="store_true", help="Use existing XML instead of extracting from image")
#     p.add_argument("--existing-xml-path", default=UPLOADED_XML_FALLBACK, help="Existing XML path to use if requested")
#     p.add_argument("--font", default=DEFAULT_FONT, help="Font path to use for text drawing")
#     args = p.parse_args()

#     # update global paths if user provided outdir
#     OUTPUT_DIR = args.outdir
#     os.makedirs(OUTPUT_DIR, exist_ok=True)
#     # update output filenames
#     RAW_XML = os.path.join(OUTPUT_DIR, "raw_poster.xml")
#     ENGLISH_XML = os.path.join(OUTPUT_DIR, "english_poster.xml")
#     RECONSTRUCTED_IMG = os.path.join(OUTPUT_DIR, "reconstructed_poster.png")
#     DEBUG_JSON = os.path.join(OUTPUT_DIR, "pipeline_debug.json")
#     DEFAULT_FONT = args.font

#     logging.info("Pipeline starting. Image: %s", args.image)
#     stats = run_pipeline(args.image, use_existing_xml=args.use_existing_xml, existing_xml_path=args.existing_xml_path)
#     logging.info("Pipeline finished. Debug JSON: %s", DEBUG_JSON)
#     print(json.dumps(stats, indent=2, ensure_ascii=False))
