import pytest
from p6_logout.secure.app import create_app as secure_app
from p6_logout.vulnerable.app import create_app as vulnerable_app


def login(app, password="alice-pass"):
    client = app.test_client()
    return client, client.post("/login", data={"password": password})


@pytest.mark.parametrize("name,cookie,after", [("bad", "session", 200), ("good", "sid", 401)])
def test_copied_cookie_after_logout(tmp_path, name, cookie, after):
    app = vulnerable_app() if name == "bad" else secure_app(tmp_path / "a.db")
    client, _ = login(app)
    stolen = client.get_cookie(cookie).value
    thief = app.test_client()
    thief.set_cookie(cookie, stolen)
    assert thief.get("/me").status_code == 200
    client.post("/logout")
    assert thief.get("/me").status_code == after


def test_expiry_wrong_password_and_flags(tmp_path):
    clock = [0]
    app = secure_app(tmp_path / "a.db", now=lambda: clock[0])
    assert login(app, "nope")[0].get("/me").status_code == 401
    client, response = login(app)
    assert "HttpOnly" in response.headers["Set-Cookie"]
    assert "SameSite=Lax" in response.headers["Set-Cookie"]
    clock[0] = 899
    assert client.get("/me").status_code == 200
    clock[0] = 900
    assert client.get("/me").status_code == 401
