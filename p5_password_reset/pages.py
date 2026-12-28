"""Pages shared by both demos."""

HOME = """<h1>{{ title }}</h1>
<h2>Log in</h2><form method=post action=/login>
<input name=username placeholder=username> <input name=password placeholder=password>
<button>Log in</button></form>
<h2>Forgot password</h2><form method=post action=/forgot>
<input name=username placeholder=username> <button>Send reset link</button></form>"""

RESET = """<h1>Choose a new password</h1><form method=post action=/reset>
<input type=hidden name=token value="{{ token }}">
{% if username %}Account <input name=username value="{{ username }}"><br>{% endif %}
New password <input name=password> <button>Change</button></form>"""


def pretend_email(username, link):
    print(f"\n--- EMAIL to {username} ---\n{link}\n", flush=True)
