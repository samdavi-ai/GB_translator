from flask import Flask, request, jsonify, send_from_directory, render_template
import os
import subprocess
import threading
import uuid
from flask_cors import CORS

app = Flask(__name__, static_folder="static", template_folder="static")
CORS(app)

BASE_DIR = r"D:\GB_translator"
INPUT_DIR = os.path.join(BASE_DIR, "input_images")
OUTPUT_DIR = os.path.join(BASE_DIR, "output_docs")
os.makedirs(INPUT_DIR, exist_ok=True)
os.makedirs(OUTPUT_DIR, exist_ok=True)

@app.route("/")
def index():
    return send_from_directory("static", "index.html")

@app.route("/upload", methods=["POST"])
def upload_file():
    if "file" not in request.files:
        return jsonify({"error": "No file part"}), 400
    
    file = request.files["file"]
    if file.filename == "":
        return jsonify({"error": "No selected file"}), 400

    # Save unique file
    ext = os.path.splitext(file.filename)[1]
    unique_name = f"{uuid.uuid4().hex}{ext}"
    input_path = os.path.join(INPUT_DIR, unique_name)
    file.save(input_path)

    # Run processing in a separate thread (simplistic approach)
    # Ideally use Celery/Redis for production queue
    thread = threading.Thread(target=process_image, args=(input_path, unique_name))
    thread.start()

    return jsonify({
        "message": "Processing started",
        "id": unique_name,
        "status": "processing"
    })

def process_image(input_path, filename):
    """
    Runs the translator script via subprocess.
    The script assumes a specific input path style, so we might need to 
    pass arguments if we refactored translator.py to accept args.
    
    Since translator.py currently has HARDCODED input paths (line 341),
    we must either:
    1. Modify translator.py to accept arguments (Recommended)
    2. Write a wrapper or modify environment var.
    
    Let's assume we modified translator.py to look for 'INPUT_IMAGE_PATH' env var.
    """
    env = os.environ.copy()
    env["INPUT_IMAGE_PATH"] = input_path
    env["OUTPUT_DIR"] = OUTPUT_DIR
    
    # We run the script
    script_path = os.path.join(BASE_DIR, "translator.py")
    try:
        result = subprocess.run(
            ["python", script_path],
            env=env,
            capture_output=True,
            text=True
        )
        print("STDOUT:", result.stdout)
        print("STDERR:", result.stderr)
        
        if result.returncode == 0:
            print(f"✅ Processing complete for {filename}")
        else:
            print(f"❌ Processing failed for {filename}")

    except Exception as e:
        print(f"❌ Execution error: {e}")

@app.route("/status/<file_id>")
def status(file_id):
    # Check if output files exist
    base_name = os.path.splitext(file_id)[0]
    output_png = os.path.join(OUTPUT_DIR, f"{base_name}_reconstructed.png")
    
    if os.path.exists(output_png):
        return jsonify({
            "status": "completed",
            "original_url": f"/files/input/{file_id}",
            "translated_url": f"/files/output/{base_name}_reconstructed.png"
        })
    else:
        # Check logs or partials? For now just say processing
        return jsonify({"status": "processing"})

@app.route("/files/input/<filename>")
def serve_input(filename):
    return send_from_directory(INPUT_DIR, filename)

@app.route("/files/output/<filename>")
def serve_output(filename):
    return send_from_directory(OUTPUT_DIR, filename)

if __name__ == "__main__":
    app.run(host="0.0.0.0", port=5000, debug=True)
