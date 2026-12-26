"""DELIBERATELY INSECURE. Learning only. NEVER DEPLOY THIS."""
from pathlib import Path
from flask import Flask, request, send_from_directory

PAGE = """<h1>VULNERABLE upload - never deploy</h1>
<form method=post action=/upload enctype=multipart/form-data>
<input type=file name=file> <button>Upload</button></form>"""


def create_app(folder=Path(__file__).with_name("uploads")):
    app = Flask(__name__)
    folder.mkdir(exist_ok=True)

    @app.get("/")
    def home():
        return PAGE

    @app.post("/upload")
    def upload():
        file = request.files["file"]
        # BUG: any type, any size, and the user's file name is trusted.
        file.save(folder / file.filename)
        return f"Saved. <a href='/files/{file.filename}'>Open file</a>"

    @app.get("/files/<name>")
    def files(name):
        # BUG: an uploaded HTML file opens as a web page and runs its script.
        return send_from_directory(folder, name)

    return app


if __name__ == "__main__":
    create_app().run(host="127.0.0.1", port=5003)
