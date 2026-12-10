import os
import uuid
from flask import Flask, request, jsonify
from werkzeug.utils import secure_filename

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
UPLOAD_FOLDER = os.path.join(BASE_DIR, "uploads")
PDF_PATH_FILE = os.path.join(BASE_DIR, "pdf_path.txt")

os.makedirs(UPLOAD_FOLDER, exist_ok=True)

app = Flask(__name__)
app.config["UPLOAD_FOLDER"] = UPLOAD_FOLDER
app.config["MAX_CONTENT_LENGTH"] = 16 * 1024 * 1024

ALLOWED_EXTENSIONS = {"pdf"}


def allowed_file(filename):
    return (
        "." in filename
        and filename.rsplit(".", 1)[1].lower() in ALLOWED_EXTENSIONS
    )


@app.route("/api/pdf_details", methods=["POST"])
def get_details():

    if "file" not in request.files:
        return jsonify({
            "error": "No file part",
            "received_files": list(request.files.keys()),
            "content_type": request.content_type
        }), 400

    file = request.files["file"]

    if not file or file.filename == "":
        return jsonify({"error": "No selected file"}), 400

    if not allowed_file(file.filename):
        return jsonify({"error": "Only PDF files are allowed"}), 400

    original_filename = secure_filename(file.filename)

    unique_filename = f"{uuid.uuid4().hex}_{original_filename}"

    file_path = os.path.join(
        app.config["UPLOAD_FOLDER"],
        unique_filename
    )

    file.save(file_path)

    # Write absolute path for RAG pipeline
    temp_path_file = PDF_PATH_FILE + ".tmp"

    with open(temp_path_file, "w", encoding="utf-8") as f:
        f.write(file_path)

    os.replace(temp_path_file, PDF_PATH_FILE)

    return jsonify({
        "message": "File uploaded successfully",
        "filename": original_filename,
        "saved_path": file_path
    }), 200


@app.errorhandler(413)
def file_too_large(error):
    return jsonify({"error": "File exceeds 16 MB limit"}), 413


if __name__ == "__main__":
    app.run(host="127.0.0.1", port=8080, debug=False)
