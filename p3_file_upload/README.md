# Project 3: Safe file upload

**Rule:** never trust an uploaded file, its name or its size. `vulnerable/` is **deliberately insecure: never deploy it.**

```mermaid
flowchart LR
  F[Uploaded file] --> S{Size, type and content OK?}
  S -- no --> R[Rejected]
  S -- yes --> N[Saved with a new name] --> D[Download only]
```

| Bug | Attack | Fix | Why it works |
|---|---|---|---|
| Any type accepted | `example.html` runs a script | Allow only PNG, JPG, PDF; download only | The browser does not open it as a page of the site |
| Name trusted for type | HTML renamed `fake.png` | Check the first bytes | A simple rename no longer passes |
| File name trusted for path | `../escaped.png` | Server picks a random name | The user's name never becomes a path |
| No size limit | Huge file | 1 MB limit | Large requests are refused |

## Live demo

1. From the repo root, **start the app first** and leave it running:
   `.\.venv\Scripts\python.exe -m p3_file_upload.vulnerable.app`
2. Open a **second** terminal and make a test file:
   `Set-Content "$HOME\Downloads\example.html" "<script>alert('XSS')</script>"`
3. Open http://127.0.0.1:5003, upload `example.html` from Downloads and click **Open file**. A popup appears.
4. Press `Ctrl+C` in the first terminal, run `.\.venv\Scripts\python.exe -m p3_file_upload.secure.app`, open http://127.0.0.1:5004 and upload it again. It is rejected.
5. Upload a real PNG, JPG or PDF. You can download it.

The path attack is shown in the tests, because browsers remove folder parts from file names.

## "Refused to connect"

Check that the app is still running, the address starts with `http://` and the port is 5003 (vulnerable) or 5004 (secure). If the app stopped, read the last error line.

## Not covered

No virus scanning. Checking the first bytes does not prove the whole file is safe: a crafted PDF or image can still carry harmful content. No login or per-user file ownership, CSRF protection, or limit on the number of uploads.
