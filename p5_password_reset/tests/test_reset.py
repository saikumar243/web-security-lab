import hashlib
import sqlite3
import threading
from concurrent.futures import ThreadPoolExecutor

import pytest
from p5_password_reset.secure.app import create_app as secure_app
from p5_password_reset.vulnerable.app import create_app as vulnerable_app

NEW = "new-password-123"


@pytest.fixture
def mails():
    return []


@pytest.fixture
def bad(tmp_path, mails):
    return vulnerable_app(tmp_path / "bad.db", mail=lambda *m: mails.append(m)).test_client()


@pytest.fixture
def good(tmp_path, mails):
    return secure_app(tmp_path / "good.db", mail=lambda *m: mails.append(m)).test_client()


def forgot(client, name="alice", **kwargs):
    return client.post("/forgot", data={"username": name}, **kwargs)


def reset(client, token, password=NEW, **extra):
    return client.post("/reset", data={"token": token, "password": password, **extra})


def login(client, name, password=NEW):
    return client.post("/login", data={"username": name, "password": password}).status_code


def token_from(mails):
    return mails[-1][1].split("token=")[1]


def test_guessed_token(bad, good):
    guess = hashlib.md5(b"alice").hexdigest()
    for client in (bad, good):
        forgot(client)
    assert reset(bad, guess, username="alice").status_code == 200
    assert reset(good, guess).status_code == 400


def test_own_link_for_another_account(bad, good, mails):
    for client, takeover in ((bad, 200), (good, 401)):
        forgot(client, "mallory")
        reset(client, token_from(mails), username="alice")
        assert login(client, "alice") == takeover
    assert login(good, "mallory") == 200  # only the owner's password changed


def test_link_works_once(bad, good, mails):
    for client, second in ((bad, 200), (good, 400)):
        forgot(client)
        token = token_from(mails)
        assert reset(client, token, username="alice").status_code == 200
        assert reset(client, token, username="alice").status_code == second


@pytest.mark.parametrize("seconds,status", [(899, 200), (901, 400)])
def test_expiry(tmp_path, mails, seconds, status):
    clock = [1000.0]
    client = secure_app(tmp_path / "t.db", mail=lambda *m: mails.append(m),
                        now=lambda: clock[0]).test_client()
    forgot(client)
    clock[0] += seconds
    assert reset(client, token_from(mails)).status_code == status


def test_new_link_cancels_old(good, mails):
    forgot(good)
    old = token_from(mails)
    forgot(good)
    assert reset(good, old).status_code == 400


def test_same_link_used_at_once(tmp_path, mails):
    barrier = threading.Barrier(3, timeout=10)
    app = secure_app(tmp_path / "r.db", mail=lambda *m: mails.append(m), pause=barrier.wait)
    forgot(app.test_client())
    token = token_from(mails)
    with ThreadPoolExecutor(3) as pool:
        codes = list(pool.map(lambda _: reset(app.test_client(), token).status_code, range(3)))
    assert sorted(codes) == [200, 400, 400]


def test_account_names_not_revealed(bad, good):
    assert forgot(bad, "nobody").status_code == 404
    known, unknown = forgot(good), forgot(good, "nobody")
    assert (known.status_code, known.text) == (unknown.status_code, unknown.text)


def test_fake_host(bad, good, mails):
    for client, poisoned in ((bad, True), (good, False)):
        forgot(client, headers={"Host": "evil.example"})
        assert ("evil.example" in mails[-1][1]) is poisoned


def test_stored_safely(good, mails, tmp_path):
    forgot(good)
    token = token_from(mails)
    con = sqlite3.connect(tmp_path / "good.db")
    assert con.execute("SELECT token_hash FROM tokens").fetchone()[0] != token
    con.close()
    assert good.get("/").headers["Referrer-Policy"] == "no-referrer"
    assert reset(good, token, "short").status_code == 400
