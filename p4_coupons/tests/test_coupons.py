import threading
from concurrent.futures import ThreadPoolExecutor

import pytest
from p4_coupons.secure.app import create_app as secure_app
from p4_coupons.vulnerable.app import create_app as vulnerable_app

FORM = {"product": "headphones", "price": "1000", "coupon": "SAVE100"}


def make(factory, path, pause=lambda: None):
    return factory(path, pause=pause)


def buy(app, **changes):
    return app.test_client().post("/checkout", data={**FORM, **changes})


@pytest.fixture
def bad(tmp_path):
    return make(vulnerable_app, tmp_path / "bad.db")


@pytest.fixture
def good(tmp_path):
    return make(secure_app, tmp_path / "good.db")


def test_price_tampering(bad, good):
    assert buy(bad, price="1", coupon="").text == "Order placed. Total: 1"
    assert buy(good, price="1", coupon="").text == "Order placed. Total: 1000"


def test_coupon_reuse(good):
    assert buy(good, coupon="save100").text == "Order placed. Total: 900"
    for spelling in ("SAVE100", "save100", " Save100 "):
        assert buy(good, coupon=spelling).status_code == 400


def test_reuse_by_changing_case(bad):
    assert buy(bad).status_code == 200
    assert buy(bad, coupon="save100").text == "Order placed. Total: 900"


@pytest.mark.parametrize("factory,expected_wins", [(vulnerable_app, 5), (secure_app, 1)])
def test_fast_repeated_requests(tmp_path, factory, expected_wins):
    # The barrier holds all 5 requests after the check, so the race always happens.
    barrier = threading.Barrier(5, timeout=5)
    app = make(factory, tmp_path / "race.db", pause=barrier.wait)
    with ThreadPoolExecutor(5) as pool:
        codes = list(pool.map(lambda _: buy(app).status_code, range(5)))
    assert codes.count(200) == expected_wins


def test_bad_input(good):
    assert buy(good, product="gold").status_code == 400
    assert buy(good, coupon="FREE").status_code == 400
