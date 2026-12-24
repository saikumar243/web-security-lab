# Project 2: Input validation

**Rule:** never trust what a user types. The `vulnerable/` app is **deliberately insecure: never deploy it.**

```mermaid
flowchart LR
  U[User input] --> V[Vulnerable app] --> X[Input runs as SQL or script]
  U --> S[Secure app] --> C{Allowed?}
  C -- no --> R[Rejected]
  C -- yes --> D[Treated only as data]
```

| Bug | Attack | Fix | Why it works |
|---|---|---|---|
| SQL injection | Username `admin' --` | `?` placeholders | Input is sent apart from the SQL command |
| Stored XSS | Comment `<script>alert('XSS')</script>` | Template escaping, plus a CSP header | `<` becomes `&lt;`, so it is shown, not run |
| Unexpected data | Quantity `-5` or `abc` | Accept only 1 to 10, limit sizes | Anything not expected is rejected |

## Live demo

1. In the VS Code terminal, from the repo root, **start the app first** and leave it running:
   `.\.venv\Scripts\python.exe -m p2_input_validation.vulnerable.app`
2. Open http://127.0.0.1:5001 in your browser.
3. Login: username `admin' --`, password anything. You get in. Press Back.
4. Guestbook: post `<script>alert('XSS')</script>`, click Back, refresh. A popup appears.
5. Order: try `-5` (negative total), then `abc` (server error).
6. Press `Ctrl+C`, run `.\.venv\Scripts\python.exe -m p2_input_validation.secure.app`, open http://127.0.0.1:5002 and repeat. All attacks fail.

Real login: `admin` / `demo-pass-123` (demo only).
To reset the demo, stop the app and delete `demo.db` in that folder.

## "Refused to connect"

- Is the app still running? The terminal must show `Running on http://127.0.0.1:...`
- Use `http`, not `https`, and the right port (5001 vulnerable, 5002 secure).
- If the terminal shows an error, read its last line. `No module named flask` means run `.\.venv\Scripts\python.exe -m pip install -e ".[dev]"`. `No module named p2_input_validation` means you are not in the repo root.

## Not covered

CSRF, login rate limiting, sessions (login only shows a message), HTTPS, other injection types, and DOM-based XSS. Flask's built-in server is for local use only.
