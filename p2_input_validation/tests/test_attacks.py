import pytest
from werkzeug.security import generate_password_hash
from p2_input_validation.secure.app import create_app as secure_app
from p2_input_validation.vulnerable.app import create_app as vulnerable_app

SCRIPT = "<script>alert('XSS')</script>"


@pytest.fixture
def bad(tmp_path):
    return vulnerable_app(tmp_path / "bad.db").test_client()


@pytest.fixture
def good(tmp_path):
    return secure_app(tmp_path / "good.db").test_client()


@pytest.mark.parametrize("form", [
    {"username": "admin' --", "password": "x"},
    {"username": "admin", "password": "' OR '1'='1"},
])
def test_sql_injection(bad, good, form):
    assert bad.post("/login", data=form).status_code == 200   # attacker gets in
    assert good.post("/login", data=form).status_code == 401  # attacker blocked


def test_real_login_still_works(good):
    ok = {"username": "admin", "password": "demo-pass-123"}
    assert good.post("/login", data=ok).status_code == 200
    wrong = {"username": "admin", "password": "nope"}
    assert good.post("/login", data=wrong).status_code == 401


def test_stored_xss(bad, good):
    for client in (bad, good):
        client.post("/comment", data={"text": SCRIPT})
    assert SCRIPT in bad.get("/").text
    page = good.get("/").text
    assert SCRIPT not in page
    assert "&lt;script&gt;" in page  # shown as plain text


def test_security_header(good):
    assert "script-src 'none'" in good.get("/").headers["Content-Security-Policy"]


@pytest.mark.parametrize("value", ["-5", "0", "11", "abc", "1.5", "", "9" * 50])
def test_bad_quantity_rejected(good, value):
    assert good.post("/order", data={"quantity": value}).status_code == 400


def test_vulnerable_accepts_bad_quantity(bad):
    assert bad.post("/order", data={"quantity": "-5"}).text == "Total: -500"
    assert bad.post("/order", data={"quantity": "abc"}).status_code == 500  # crash


def test_missing_and_normal_quantity(good):
    assert good.post("/order", data={}).status_code == 400
    assert good.post("/order", data={"quantity": "2"}).text == "Total: 200"


def test_comment_length(bad, good):
    long = {"text": "a" * 201}
    assert bad.post("/comment", data=long).status_code == 200
    assert good.post("/comment", data=long).status_code == 400
    assert good.post("/comment", data={"text": "   "}).status_code == 400


def test_huge_request_rejected(bad, good):
    huge = {"text": "a" * 20_000}
    assert bad.post("/comment", data=huge).status_code == 200
    assert good.post("/comment", data=huge).status_code == 413


def test_sql_injection_with_fake_hash(bad, good):
    # Stronger attack: inject a fake database row holding the attacker's own
    # password hash. Password hashing alone does not stop this.
    name = f"x' UNION SELECT '{generate_password_hash('x')}' --"
    form = {"username": name, "password": "x"}
    assert bad.post("/login", data=form).status_code == 200
    assert good.post("/login", data=form).status_code == 401
