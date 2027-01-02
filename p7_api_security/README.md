# Project 7: API security

`vulnerable/` is **deliberately insecure: never deploy it.**

```mermaid
flowchart LR
  A[API request] --> T{Valid user token?} --> L{Within limit?} --> O{Your data?} --> G[Answer]
```

| Bug | Fix | Why it works |
|---|---|---|
| One key shared inside the app | A token for each user | The server knows who is calling |
| Any note can be read | Ownership check | You get only your data |
| Unlimited guessing | Rate limit | Guessing becomes slow |

## Live demo

1. From the repo root, **start the app first** and leave it running:
   `.\.venv\Scripts\python.exe -m p7_api_security.vulnerable.app`
2. In a **second** terminal, log in as Alice and read Bob's note:
   ```powershell
   $t = (Invoke-RestMethod http://127.0.0.1:5011/api/login -Method Post -ContentType "application/json" -Body '{"username":"alice","password":"alice-pass"}').token
   Invoke-RestMethod http://127.0.0.1:5011/api/notes/2 -Headers @{Authorization="Bearer $t"}
   ```
   **Bob's note appears.**
3. Press `Ctrl+C` in the first terminal and run `.\.venv\Scripts\python.exe -m p7_api_security.secure.app`.
4. Run the two commands again with port `5012`. You get **not found**.

## "Refused to connect"

Check that the app is still running, the address starts with `http://` and the port is 5011 (vulnerable) or 5012 (secure). These are APIs, so the home page shows Not Found; use the commands above.

## Not covered

HTTPS, hashed passwords, token logout, and shared storage for tokens and limits (they reset on restart). The login limit is per IP address only.
