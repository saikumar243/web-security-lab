"""Fixed version. Still a learning app, not production ready."""
import uuid
from pathlib import Path
from flask import Flask, request, send_from_directory

PAGE = """<h1>Secure upload</h1>
<p>PNG, JPG or PDF, up to 1 MB.</p>
<form method=post action=/upload enctype=multipart/form-data>
<input type=file name=file> <button>Upload</button></form>"""

# Allowed extensions and the first bytes each real file starts with.
ALLOWED = {
    ".png": b"\x89PNG\r\n\x1a\n",
    ".jpg": b"\xff\xd8\xff",
    ".pdf": b"%PDF-",
}


def create_app(folder=Path(__file__).with_name("uploads")):
    app = Flask(__name__)
    app.config["MAX_CONTENT_LENGTH"] = 1024 * 1024  # FIX: size limit
    folder.mkdir(exist_ok=True)

    @app.get("/")
    def home():
        return PAGE

    @app.post("/upload")
    def upload():
        file = request.files.get("file")
        if file is None or not file.filename:
            return "Choose a file", 400
        ext = Path(file.filename).suffix.lower()
        if ext not in ALLOWED:  # FIX: allow list of types
            return "Only PNG, JPG and PDF are allowed", 400
        start = file.stream.read(len(ALLOWED[ext]))
        file.stream.seek(0)
        if start != ALLOWED[ext]:  # FIX: check the content, not only the name
            return "File content does not match its type", 400
        name = uuid.uuid4().hex + ext  # FIX: the server picks the name
        file.save(folder / name)
        return f"Saved. <a href='/files/{name}'>Download file</a>"

    @app.get("/files/<name>")
    def files(name):
        # FIX: download the file, never show it as a page of this site.
        response = send_from_directory(folder, name, as_attachment=True)
        response.headers["X-Content-Type-Options"] = "nosniff"
        return response

    return app


if __name__ == "__main__":
    create_app().run(host="127.0.0.1", port=5004)
