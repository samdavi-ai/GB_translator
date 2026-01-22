import google.generativeai as genai
import os
import re
import base64
from pathlib import Path
from PIL import Image
from io import BytesIO

# Configure API Key
GENAI_API_KEY = os.getenv("GOOGLE_API_KEY")
if not GENAI_API_KEY:
    # Fallback/Debug check (remove in production if strict)
    GENAI_API_KEY = os.getenv("GEMINI_API_KEY")

if GENAI_API_KEY:
    genai.configure(api_key=GENAI_API_KEY)

def reconstruct_poster(xml_path, output_image_path):
    """
    Reads a translated XML file containing layout and English text,
    sends it to Gemini 2.5 Pro (or Flash) to generate a realistic poster,
    and saves the output PNG.
    """
    
    xml_path = Path(xml_path)
    if not xml_path.exists():
        print(f"❌ XML file not found: {xml_path}")
        return None

    print(f"🎨 Reconstructing image from: {xml_path.name}")

    with open(xml_path, "r", encoding="utf-8") as f:
        xml_content = f.read()

    # Refined prompt for image generation capabilities of the model
    # Note: If the model supports true 'image generation' natively, we use that. 
    # Current Gemini 2.5 Pro is multimodal text-to-text/code, but often used for 'visual' tasks via code or descriptions.
    # However, user request implies "recreate the image". 
    # If the user has access to a model that outputs images (like Imagen or a specific Gemini capability), we'd use that.
    # For this script, we assume the model can return a Base64 image string if prompted correctly 
    # OR we use it to generate Python code to draw the image (HTML/Canvas/PIL).
    # 
    # User Request: "use the gemini api key to recreae the imaga"
    # Strategy: Ask for a Base64 PNG directly.

    prompt = f"""
    You are an expert graphic designer and rendering engine.
    
    TASK:
    Recreate the poster described in the XML below.
    - The XML contains "translated_texts" (English) and "source_texts" (original).
    - It might also contain layout coordinates from the previous step.
    - If specific layout coordinates are missing, INFER a professional, balanced layout suitable for a poster.
    - Use a clean, modern style.
    - Use the ENGLISH text for the content.
    - Matches the likely theme (e.g., religious, event, announcement) based on the text.
    
    XML DATA:
    {xml_content}
    
    OUTPUT REQUIREMENT:
    - You must generate a fully rendered PNG image of this poster.
    - Return ONLY the Base64 encoded string of the PNG image.
    - Do not wrap it in JSON or Markdown blocks if possible, or just provide the raw Base64 string.
    - If you cannot generate an image directly, generate a robust Python script using PIL (Pillow) to draw this exact poster and print the Base64 of the final image.
    """

    # We will try the "Generate Content" approach. 
    # If the model is purely text-based, this might fail to "draw" pixels directly.
    # However, 2.5 Pro / Flash are highly capable. Let's try the direct Base64 request first.
    
    model = genai.GenerativeModel("models/gemini-2.0-flash-exp") # Using Flash for speed/multimodal, or Pro.
    # Fallback to Pro if Flash isn't available or preferred
    # model = genai.GenerativeModel("models/gemini-1.5-pro") 

    try:
        response = model.generate_content(prompt)
        text_response = response.text
        
        # Clean up response to find Base64
        # Common patterns: "data:image/png;base64,..." or just "iVBOR..."
        # or inside a code block.
        
        base64_str = None
        
        # 1. Check for data URI
        match = re.search(r"data:image\/\w+;base64,([A-Za-z0-9+/=]+)", text_response)
        if match:
            base64_str = match.group(1)
        else:
            # 2. Check for long continuous base64-like string
            # This is risky as it might catch other things, but let's try finding a large block.
            candidates = re.findall(r"([A-Za-z0-9+/=]{1000,})", text_response)
            if candidates:
                # Pick the longest candidate
                base64_str = max(candidates, key=len)

        if base64_str:
            img_data = base64.b64decode(base64_str)
            with open(output_image_path, "wb") as f:
                f.write(img_data)
            print(f"✅ Reconstructed poster saved to: {output_image_path}")
            return str(output_image_path)
        else:
            print("⚠️ Model did not return a valid Base64 image string.")
            print("Response preview:", text_response[:200])
            return None

    except Exception as e:
        print(f"❌ Error during reconstruction: {e}")
        return None

if __name__ == "__main__":
    # Test run
    # Assume we have a translated XML from a previous run
    test_xml = r"D:\GB_translator\output_docs\test_data_translation.xml"
    output_png = r"D:\GB_translator\output_docs\test_data_reconstructed.png"
    if os.path.exists(test_xml):
        reconstruct_poster(test_xml, output_png)
    else:
        print("Test XML not found. Run the translator logic first.")
