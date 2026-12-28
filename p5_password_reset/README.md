# Project 5: Password reset

**Rule:** only someone who can read the owner's email may reset the password. `vulnerable/` is **deliberately insecure: never deploy it.**

```mermaid
flowchart LR
  F[Forgot password] --> E[Random link sent to owner] --> C{Valid, unused, not expired?}
  C -- yes --> P[Change that owner's password]
  C -- no --> R[Rejected]
```

| Bug | Attack | Fix | Why it works |
|---|---|---|---|
| Guessable token | Work out `md5("alice")` | Long random token, stored hashed | It cannot be guessed |
| Account taken from the form | Use your own link, type `alice` | Account comes from the token | The link belongs to one person |
| Link never dies | Reuse an old link | One use, 15 minutes | Old links are useless |
| Fake `Host` header | Link points to an attacker | Fixed address | The request cannot change it |
| Different replies | Find which accounts exist | Same reply for all | The message gives nothing away |

## Live demo

The "email" is printed in the terminal. No real email is sent.

1. From the repo root, **start the app first** and leave it running:
   `.\.venv\Scripts\python.exe -m p5_password_reset.vulnerable.app`
2. Open http://127.0.0.1:5007. Under **Forgot password**, enter `mallory` (the attacker).
3. Copy the link from the terminal into the browser.
4. Change **Account** to `alice`, set a new password and click **Change**.
5. Go to the home page and log in as `alice` with that password. **The attacker is in.**
6. Press `Ctrl+C`, run `.\.venv\Scripts\python.exe -m p5_password_reset.secure.app`, open http://127.0.0.1:5008 and repeat with a password of 10+ characters. There is no Account box, and only Mallory's password changes.

## "Refused to connect"

Check that the app is still running, the address starts with `http://` and the port is 5007 (vulnerable) or 5008 (secure).

## Not covered

Real email, a hacked email inbox, rate limiting, CSRF protection, ending existing login sessions, two-factor login, and timing differences that might still reveal accounts.
