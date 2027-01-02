from p7_api_security.secure.app import create_app as secure_app
from p7_api_security.vulnerable.app import create_app as vulnerable_app


def login(client, password="alice-pass"):
    return client.post("/api/login", json={"username": "alice", "password": password})


def get(client, token, note=1):
    return client.get(f"/api/notes/{note}", headers={"Authorization": f"Bearer {token}"}).status_code


def test_extracted_app_key():
    bad, good = vulnerable_app().test_client(), secure_app().test_client()
    assert get(bad, "mobile-secret-123", 2) == 200
    assert get(good, "mobile-secret-123", 2) == 401


def test_other_users_note():
    for app, status in ((vulnerable_app(), 200), (secure_app(), 404)):
        client = app.test_client()
        token = login(client).json["token"]
        assert get(client, token, 1) == 200
        assert get(client, token, 2) == status


def test_password_guessing():
    for app, last in ((vulnerable_app(), 200), (secure_app(), 429)):
        client = app.test_client()
        for _ in range(5):
            assert login(client, "guess").status_code == 401
        assert login(client).status_code == last


def test_expiry_rate_limit_and_bad_json():
    clock = [1000]
    client = secure_app(now=lambda: clock[0]).test_client()
    assert client.post("/api/login", data="junk").status_code == 400
    token = login(client).json["token"]
    assert [get(client, token) for _ in range(21)] == [200] * 20 + [429]
    clock[0] += 900
    assert get(client, token) == 401
