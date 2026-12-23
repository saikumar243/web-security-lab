"""Alice (user 1) attacks Bob (user 2, order 102)."""
import pytest

from project1_access_control.secure.app import create_app as secure_app
from project1_access_control.vulnerable.app import create_app as vulnerable_app

ATTACKS = ["/users/2", "/orders/102", "/orders?user_id=2"]
BOB_SECRETS = ["bob@example.com", "Headphones", "Headphones"]


def login_alice(factory, tmp_path):
    client = factory(tmp_path / "test.db").test_client()
    response = client.post("/login", data={"username": "alice", "password": "alice-pass"})
    assert response.status_code == 302
    return client


@pytest.mark.parametrize("url, secret", list(zip(ATTACKS, BOB_SECRETS)))
def test_attack_works_on_vulnerable(tmp_path, url, secret):
    response = login_alice(vulnerable_app, tmp_path).get(url)
    assert response.status_code == 200
    assert secret in response.get_data(as_text=True)


@pytest.mark.parametrize("url, status", [("/users/2", 404), ("/orders/102", 404),
                                         ("/orders?user_id=2", 200)])
def test_attack_fails_on_secure(tmp_path, url, status):
    response = login_alice(secure_app, tmp_path).get(url)
    assert response.status_code == status
    body = response.get_data(as_text=True)
    assert "bob@example.com" not in body and "Headphones" not in body


@pytest.mark.parametrize("url, own", [("/users/1", "alice@example.com"),
                                      ("/orders/101", "Keyboard"),
                                      ("/orders", "Keyboard")])
def test_owner_can_still_see_own_data(tmp_path, url, own):
    response = login_alice(secure_app, tmp_path).get(url)
    assert response.status_code == 200
    assert own in response.get_data(as_text=True)


@pytest.mark.parametrize("url", ["/users/1", "/orders/101", "/orders"])
def test_logged_out_visitor_is_blocked(tmp_path, url):
    client = secure_app(tmp_path / "test.db").test_client()
    assert client.get(url).status_code == 401


def test_wrong_password_is_rejected(tmp_path):
    client = secure_app(tmp_path / "test.db").test_client()
    response = client.post("/login", data={"username": "alice", "password": "nope"})
    assert response.status_code == 401
    assert client.get("/users/1").status_code == 401
