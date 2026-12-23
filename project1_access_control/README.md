# Project 1: Access control

**Bug:** the app checks that you are logged in, but not that the data is yours.
This is often called IDOR (Insecure Direct Object Reference).

**Attack:** log in as Alice (`alice` / `alice-pass`), then open
`/users/2`, `/orders/102` or `/orders?user_id=2`. You see Bob's data.

**Fix:** on every request, compare the data's owner with the logged-in user.
The user ID comes from the signed session cookie, not from the URL.

**Why it works:** you can type any URL, but you cannot change who the server
knows you are without its secret key.

**Try it** (from the repo root, one version at a time, stop with Ctrl+C):

```powershell
.\.venv\Scripts\python.exe -m project1_access_control.vulnerable.app
.\.venv\Scripts\python.exe -m project1_access_control.secure.app
```

Then open http://127.0.0.1:5000. Never deploy the vulnerable version.

**Not covered:** admin or other roles, editing or deleting data, CSRF,
login rate limiting, HTTPS, logout and session expiry. The secure version is
only secure against the access-control bug above.
