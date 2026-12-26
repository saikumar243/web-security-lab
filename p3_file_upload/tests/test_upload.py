import io
import re

import pytest
from p3_file_upload.secure.app import create_app as secure_app
from p3_file_upload.vulnerable.app import create_app as vulnerable_app

HTML = b"<script>alert('XSS')</script>"
PNG = b"\x89PNG\r\n\x1a\n" + b"demo"


@pytest.fixture
def bad(tmp_path):
    return vulnerable_app(tmp_path / "bad").test_client()


@pytest.fixture
def good(tmp_path):
    return secure_app(tmp_path / "good").test_client()


def send(client, name, data):
    return client.post("/upload", data={"file": (io.BytesIO(data), name)})


def link(response):
    return re.search(r"href='([^']+)'", response.text).group(1)


def test_html_upload(bad, good):
    assert send(bad, "evil.html", HTML).status_code == 200
    with bad.get("/files/evil.html") as page:
        assert page.mimetype == "text/html"  # the script would run
    assert send(good, "evil.html", HTML).status_code == 400


@pytest.mark.parametrize("name,data", [
    ("fake.png", HTML),       # disguised content
    ("photo.html", PNG),      # real image start, dangerous extension
    ("a.png.html", HTML),     # double extension
    ("empty.pdf", b""),
])
def test_bad_files_rejected(good, name, data):
    assert send(good, name, data).status_code == 400


def test_path_traversal(bad, good, tmp_path):
    send(bad, "../escaped.png", PNG)
    assert (tmp_path / "escaped.png").exists()  # written outside uploads
    (tmp_path / "escaped.png").unlink()
    assert send(good, "../escaped.png", PNG).status_code == 200
    assert not (tmp_path / "escaped.png").exists()
    assert len(list((tmp_path / "good").iterdir())) == 1


def test_size_limit(bad, good):
    big = PNG + b"a" * (1024 * 1024)
    assert send(bad, "big.png", big).status_code == 200
    assert send(good, "big.png", big).status_code == 413


@pytest.mark.parametrize("name,data", [
    ("a.png", PNG), ("b.JPG", b"\xff\xd8\xffdemo"), ("c.pdf", b"%PDF-demo"),
])
def test_good_files_download_safely(good, name, data):
    url = link(send(good, name, data))
    assert re.fullmatch(r"/files/[0-9a-f]{32}\.(png|jpg|pdf)", url)  # new random name
    with good.get(url) as response:
        assert response.data == data
        assert response.headers["Content-Disposition"].startswith("attachment")
        assert response.headers["X-Content-Type-Options"] == "nosniff"


def test_no_file(good):
    assert good.post("/upload", data={}).status_code == 400
