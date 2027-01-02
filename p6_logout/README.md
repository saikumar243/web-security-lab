# Project 6: Safe logout

`vulnerable/` is **deliberately insecure: never deploy it.**

```mermaid
flowchart LR
  L[Log out] --> D[Server deletes the session] --> R[Old cookie is rejected]
```

| Bug | Fix | Why it works |
|---|---|---|
| Old cookie works after logout | Server-side session list | A deleted session cannot be used |
| Login lasts too long | 15 minute expiry | Stolen cookies stop working |

## Live demo

1. From the repo root, **start the app first** and leave it running:
   `.\.venv\Scripts\python.exe -m p6_logout.vulnerable.app`
2. Open http://127.0.0.1:5009 and click **Log in as alice**.
3. Press **F12**, open **Application > Cookies** and copy the value of `session`.
4. Go back to the home page, click **Log out**, and check that **My account** says to log in.
5. In F12, add a cookie named `session` with the copied value. Refresh **My account**: you are in again.
6. Press `Ctrl+C`, run `.\.venv\Scripts\python.exe -m p6_logout.secure.app`, open http://127.0.0.1:5010 and repeat with the `sid` cookie. It is rejected.

## "Refused to connect"

Check that the app is still running, the address starts with `http://` and the port is 5009 (vulnerable) or 5010 (secure).

## Not covered

HTTPS and the `Secure` cookie flag (needed on a real site), CSRF tokens, logging out all devices and login rate limiting.
