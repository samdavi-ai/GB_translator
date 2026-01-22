# # # # import google.generativeai as genai
# # # # import os, base64, re

# # # # genai.configure(api_key=os.getenv("GOOGLE_API_KEY"))

# # # # xml_path = r"D:\GB_translator\input_images\test_data_ocr_translated_v3.xml"
# # # # with open(xml_path, "r", encoding="utf-8") as f:
# # # #     xml_data = f.read()

# # # # prompt = f"""
# # # # You are a rendering assistant.
# # # # Recreate the following XML layout as an image poster.

# # # # - Follow width, height, background_color, coordinates, and colors.
# # # # - Use Tamil fonts for Tamil text, English for English text.
# # # # - Maintain visual fidelity to the XML structure.
# # # # - Return a BASE64 encoded PNG image — nothing else.

# # # # XML:
# # # # {xml_data}
# # # # """

# # # # model = genai.GenerativeModel(model_name="models/gemini-2.5-pro")
# # # # print("🎨 Generating base64 PNG via Gemini...")

# # # # response = model.generate_content(
# # # #     [prompt],
# # # #     generation_config=genai.types.GenerationConfig(
# # # #         temperature=0.2,
# # # #         max_output_tokens=8192
# # # #     )
# # # # )

# # # # # Extract base64 data safely
# # # # b64_data = re.search(r"([A-Za-z0-9+/=]{100,})", response.text or "")
# # # # if not b64_data:
# # # #     raise ValueError("⚠️ Gemini did not return valid base64 data.")
# # # # image_bytes = base64.b64decode(b64_data.group(1))

# # # # output_path = r"D:\GB_translator\recreated_by_gemini.png"
# # # # with open(output_path, "wb") as f:
# # # #     f.write(image_bytes)

# # # # print(f"✅ Gemini-generated image saved → {output_path}")









# # # # xml2img_openai.py
# # # # ------------------------------------------------------------
# # # # Create a poster image from XML layout using OpenAI gpt-image-1
# # # # ------------------------------------------------------------
# # # # Requirements:
# # # #   pip install -U openai
# # # #   Set your key: setx OPENAI_API_KEY "sk-xxxxx"
# # # #   Optional: Verify your organization in OpenAI dashboard
# # # # ------------------------------------------------------------

# # # from openai import OpenAI
# # # import os, base64

# # # # 1️⃣ Configure client
# # # api_key = os.getenv("OPENAI_API_KEY")
# # # if not api_key:
# # #     raise EnvironmentError("❌ Missing OPENAI_API_KEY environment variable.")
# # # client = OpenAI(api_key=api_key)

# # # # 2️⃣ Load your XML layout file
# # # xml_path = r"D:\GB_translator\input_images\test_data_ocr_translated_v3.xml"
# # # if not os.path.exists(xml_path):
# # #     raise FileNotFoundError(f"❌ XML file not found at {xml_path}")

# # # with open(xml_path, "r", encoding="utf-8") as f:
# # #     xml_data = f.read()

# # # # 3️⃣ Create the prompt for image generation
# # # prompt = f"""
# # # Create a realistic, high-quality poster based on the following XML layout.

# # # Each <line> contains:
# # # - Text (Tamil and/or English)
# # # - Coordinates (x, y)
# # # - font_color
# # # - font_size
# # # - font_weight
# # # - The document specifies background_color, width, and height.

# # # Rules:
# # # - Recreate the layout faithfully (colors, fonts, spacing).
# # # - Use proper Tamil Unicode fonts for Tamil text and clean modern fonts for English text.
# # # - Match the background color and proportions described in the XML.
# # # - Render all Tamil text clearly.
# # # - Output a single, visually polished poster.

# # # XML:
# # # {xml_data}
# # # """

# # # # 4️⃣ Generate the image with GPT-Image-1
# # # print("🎨 Generating poster with gpt-image-1... please wait...")

# # # response = client.images.generate(
# # #     model="gpt-image-1",
# # #     prompt=prompt,
# # #     size="1536x1024"  # ✅ Supported values: 1024x1024, 1024x1536, 1536x1024, or "auto"
# # # )

# # # # 5️⃣ Extract and decode the image
# # # try:
# # #     image_base64 = response.data[0].b64_json
# # #     image_bytes = base64.b64decode(image_base64)
# # # except Exception as e:
# # #     raise ValueError(f"⚠️ Failed to decode image data: {e}")

# # # # 6️⃣ Save to file
# # # output_path = r"D:\GB_translator\recreated_by_openai.png"
# # # with open(output_path, "wb") as f:
# # #     f.write(image_bytes)

# # # print(f"✅ Image saved successfully → {output_path}")
# # import base64
# # import xml.etree.ElementTree as ET

# # def xml_to_image(xml_path, output_image_path):
# #     tree = ET.parse(xml_path)
# #     root = tree.getroot()

# #     encoded = root.find("Base64").text
# #     img_bytes = base64.b64decode(encoded)

# #     with open(output_image_path, "wb") as img_file:
# #         img_file.write(img_bytes)

# # xml_to_image("output.xml", "reconstructed.jpg")

































































# # import base64
# # import re
# # import os
# # from xml.etree import ElementTree as ET

# # # NEW OpenAI client
# # from openai import OpenAI
# # client = OpenAI()


# # # ---------------------------------------------------------
# # # CONFIG
# # # ---------------------------------------------------------
# # # Loads API key from environment variable
# # # Example: setx OPENAI_API_KEY "your-key"
# # api_key = os.getenv("OPENAI_API_KEY")
# # if not api_key:
# #     raise ValueError("❌ ERROR: OPENAI_API_KEY environment variable is not set!")


# # # ---------------------------------------------------------
# # # STEP 1: Attempt strict XML parsing
# # # ---------------------------------------------------------
# # def strict_xml_extract(xml_text):
# #     try:
# #         root = ET.fromstring(xml_text)
# #         assets = root.find("assets")
# #         if assets is None:
# #             return None

# #         for asset in assets:
# #             if asset.get("id") == "full_poster":
# #                 return asset.text.strip()
# #     except Exception:
# #         return None


# # # ---------------------------------------------------------
# # # STEP 2: Fallback CDATA extraction (regex)
# # # ---------------------------------------------------------
# # def regex_extract_cdata(xml_text):
# #     match = re.search(r"<!\[CDATA\[(.*?)\]\]>", xml_text, re.S)
# #     if match:
# #         return match.group(1).strip()
# #     return None


# # # ---------------------------------------------------------
# # # STEP 3: Fix malformed XML using OpenAI (NEW API)
# # # ---------------------------------------------------------
# # def fix_xml_with_openai(xml_text):
# #     print("🛠 Fixing XML via OpenAI...")

# #     response = client.chat.completions.create(
# #         model="gpt-4.1-mini",
# #         messages=[
# #             {
# #                 "role": "system",
# #                 "content": (
# #                     "Fix XML syntax errors, mismatched tags, truncated ends. "
# #                     "IMPORTANT: DO NOT change, trim, modify, or reformat CDATA content."
# #                 )
# #             },
# #             {"role": "user", "content": xml_text}
# #         ]
# #     )

# #     return response.choices[0].message.content


# # # ---------------------------------------------------------
# # # STEP 4: Save image from base64
# # # ---------------------------------------------------------
# # def save_png(base64_data, output_path="reconstructed_via_openai.png"):
# #     print("🖼 Writing PNG file...")
# #     img_bytes = base64.b64decode(base64_data)

# #     if not img_bytes.startswith(b"\x89PNG"):
# #         print("⚠ Warning: This does not look like a PNG header!")

# #     with open(output_path, "wb") as f:
# #         f.write(img_bytes)

# #     return output_path


# # # ---------------------------------------------------------
# # # MAIN ENGINE
# # # ---------------------------------------------------------
# # def convert_xml_to_image(xml_file_path):

# #     print("\n==============================")
# #     print(" XML → IMAGE PROCESS STARTED ")
# #     print("==============================")

# #     print("\n📄 Loading XML...")
# #     raw_xml = open(xml_file_path, "r", errors="ignore").read()

# #     # Fix XML using OpenAI
# #     fixed_xml = fix_xml_with_openai(raw_xml)

# #     # Strict parse
# #     print("\n🔍 Attempting strict XML parsing...")
# #     data = strict_xml_extract(fixed_xml)

# #     # Fallback
# #     if not data:
# #         print("❌ Strict parse failed. Trying regex fallback...")
# #         data = regex_extract_cdata(fixed_xml)

# #     if not data:
# #         raise ValueError("❌ Could NOT extract CDATA image!")

# #     # Save PNG
# #     output_path = save_png(data)

# #     print("\n✅ DONE — IMAGE REBUILT SUCCESSFULLY!")
# #     print("📁 Saved at:", output_path)
# #     print("\n==============================")

# #     return output_path


# # # ---------------------------------------------------------
# # # EXECUTE
# # # ---------------------------------------------------------
# # if __name__ == "__main__":
# #     convert_xml_to_image(
# #         r"D:\GB_translator\reconstructed_poster_master_openai.xml"
# #     )




import os
import re
import base64
from pathlib import Path
from io import BytesIO
from datetime import datetime
from PIL import Image

# -------------------------------------------------------------------
# INPUT: Path of the XML file we want to process
# -------------------------------------------------------------------
# This XML contains image data (base64 encoded PNG/JPG inside CDATA or <asset> tag)
INPUT_XML = r"D:\GB_translator\input_images\img3_enhanced_ocr_translated.xml"

# -------------------------------------------------------------------
# OUTPUT: Folder where the extracted image will be saved
# -------------------------------------------------------------------
OUTPUT_DIR = Path(r"D:\GB_translator\output")

# -------------------------------------------------------------------
# OUTPUT XML COPY: Folder where the script stores a copy of the XML
# -------------------------------------------------------------------
# This is used so each XML can be archived with a unique name.
OUTPUT_XML_DIR = Path(r"D:\GB_translator\output")


# -------------------------------------------------------------------
# FUNCTION: Extract data URLs
# Example match:
#   data:image/png;base64,AAAABBBBCCC...
# -------------------------------------------------------------------
def extract_data_urls(xml_text):
    return re.findall(
        r"data:image\/(png|jpeg|jpg);base64,([A-Za-z0-9+/=\r\n]+)",
        xml_text
    )


# -------------------------------------------------------------------
# FUNCTION: Extract <asset> ... </asset> blocks
# These blocks usually contain raw base64 or CDATA images
# -------------------------------------------------------------------
def extract_all_assets(xml_text):
    return re.findall(
        r"<asset[^>]*>(.*?)</asset>",
        xml_text,
        re.S  # DOTALL mode → allows "." to match newlines
    )


# -------------------------------------------------------------------
# FUNCTION: Extract CDATA from any text
# CDATA format:
#     <![CDATA[ base64datahere ]]>
# -------------------------------------------------------------------
def extract_cdata(text):
    m = re.search(r"<!\[CDATA\[(.*?)\]\]>", text, re.S)
    return m.group(1).strip() if m else None


# -------------------------------------------------------------------
# FUNCTION: Clean & decode base64 string
# Removes invalid characters and fixes '=' padding before decoding
# -------------------------------------------------------------------
def decode_base64_to_bytes(b64_str):
    # Remove all characters that are NOT base64
    s = re.sub(r"[^A-Za-z0-9+/=]", "", b64_str)

    # Add correct padding if missing
    s += "=" * (-len(s) % 4)

    # Convert base64 → bytes
    return base64.b64decode(s)


# -------------------------------------------------------------------
# FUNCTION: Save bytes as a PNG image
# This function:
#   • ensures output folder exists
#   • opens bytes as an image using PIL
#   • saves it as PNG
# -------------------------------------------------------------------
def save_image(img_bytes, output_path):
    OUTPUT_DIR.mkdir(parents=True, exist_ok=True)

    img = Image.open(BytesIO(img_bytes))
    img.save(output_path, "PNG")

    print("✅ Image saved:", output_path)


# -------------------------------------------------------------------
# FUNCTION: Save a copy of the XML dynamically
# WHY?
#   • Keeps an archive of processed XML files
#   • Adds timestamp to avoid overwriting
#   • Useful for debugging & organizing
# -------------------------------------------------------------------
def save_output_xml(xml_text, original_filename):
    OUTPUT_XML_DIR.mkdir(parents=True, exist_ok=True)

    # Generate a unique timestamp
    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")

    # Example output filename:
    #   test_data_2_20250114_103000.xml
    new_xml_name = f"{original_filename}_{timestamp}.xml"
    output_path = OUTPUT_XML_DIR / new_xml_name

    # Write XML text into new file
    with open(output_path, "w", encoding="utf-8") as f:
        f.write(xml_text)

    print("📁 XML saved:", output_path)


# -------------------------------------------------------------------
# MAIN FUNCTION: Read XML → Extract Image → Save Image → Save XML
# -------------------------------------------------------------------
def convert_xml_to_image():
    xml_path = Path(INPUT_XML)

    if not xml_path.exists():
        print("❌ XML not found:", xml_path)
        return

    # Read the XML content as plain text
    xml_text = xml_path.read_text(errors="ignore")

    # Save XML to output folder with dynamic timestamp
    save_output_xml(xml_text, xml_path.stem)

    print("🔍 Searching for base64 image...")

    # ---------------------------------------------------------------
    # 1) TRY DATA-URL FORMAT FIRST
    # Example:
    #   data:image/png;base64,AAAAA...
    # ---------------------------------------------------------------
    urls = extract_data_urls(xml_text)
    if urls:
        print("🎯 Found using DATA-URL")

        # urls[0][1] → base64 content
        img_bytes = decode_base64_to_bytes(urls[0][1])

        # Save image: dynamic filename
        output_img = OUTPUT_DIR / f"{xml_path.stem}_reconstructed_.png"
        save_image(img_bytes, output_img)
        return

    # ---------------------------------------------------------------
    # 2) TRY ASSET BLOCKS
    # Example:
    #   <asset>
    #       <![CDATA[ base64data ]]
    #   </asset>
    # ---------------------------------------------------------------
    assets = extract_all_assets(xml_text)
    for a in assets:

        # Try extracting base64 from CDATA
        c = extract_cdata(a)
        b64 = c if c else a.strip()

        # Anything shorter than 100 chars is not image-long enough
        if len(b64) > 100:
            print("🎯 Found using ASSET")

            img_bytes = decode_base64_to_bytes(b64)

            output_img = OUTPUT_DIR / f"{xml_path.stem}_reconstructed.png"
            save_image(img_bytes, output_img)
            return

    # ---------------------------------------------------------------
    # 3) NO IMAGE FOUND
    # ---------------------------------------------------------------
    print("❌ No image found in XML!")


# -------------------------------------------------------------------
# RUN CONVERSION
# -------------------------------------------------------------------
if __name__ == "__main__":

    convert_xml_to_image()













