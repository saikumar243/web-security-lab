# web-security-lab

Small web apps that show common security bugs and how to fix them.
Built with Python, Flask, SQLite and pytest.

> **Warning:** everything in a `vulnerable/` folder is insecure on purpose.
> Run it only on your own computer. **Never deploy it.**

| # | Project | Status |
|---|---------|--------|
| 1 | [Access control](project1_access_control/) | Done |
| 2 | [Input validation](p2_input_validation/) (SQL injection, XSS, bad form data) | Done |
| 3 | [Safe file upload](p3_file_upload/) | Done |
| 4 | [Shopping coupons](p4_coupons/) | Done |
| 5 | [Password reset](p5_password_reset/) | Done |
| 6 | [Safe logout](p6_logout/) | Done |
| 7 | [API security](p7_api_security/) | Done |

## Project 1 in one picture

Alice is logged in and asks for Bob's profile.

```mermaid
flowchart LR
    A["Alice opens /users/2"] --> V{"Which version?"}
    V -->|vulnerable| L["Checks only: logged in?"] --> B["Shows Bob's data ❌"]
    V -->|secure| O["Also checks: is this yours?"] --> N["Not Found ✅"]
```

## Project 2 in one picture

```mermaid
flowchart LR
    U["User types input"] --> V{"Which version?"}
    V -->|vulnerable| B["Input can run as SQL or script ❌"]
    V -->|secure| G["Input is checked and treated as data ✅"]
```

## Project 3 in one picture

```mermaid
flowchart LR
    U["User uploads a file"] --> V{"Which version?"}
    V -->|vulnerable| B["Any file is saved and opened ❌"]
    V -->|secure| G["Type, content and size are checked ✅"]
```

## Project 4 in one picture

```mermaid
flowchart LR
    U["5 fast coupon requests"] --> V{"Which version?"}
    V -->|vulnerable| B["Discount given 5 times ❌"]
    V -->|secure| G["Discount given once ✅"]
```

## Project 5 in one picture

```mermaid
flowchart LR
    U["Attacker uses own reset link"] --> V{"Which version?"}
    V -->|vulnerable| B["Can change Alice's password ❌"]
    V -->|secure| G["Can change only own password ✅"]
```

## Project 6 in one picture

```mermaid
flowchart LR
    U["Log out, then reuse the old cookie"] --> V{"Which version?"}
    V -->|vulnerable| B["Still logged in ❌"]
    V -->|secure| G["Rejected ✅"]
```

## Project 7 in one picture

```mermaid
flowchart LR
    U["App asks for another user's note"] --> V{"Which version?"}
    V -->|vulnerable| B["Note is shown ❌"]
    V -->|secure| G["Not found ✅"]
```

## Setup (Windows PowerShell)

Run these in the folder that contains `pyproject.toml`:

```powershell
py -m venv .venv
.\.venv\Scripts\python.exe -m pip install -e ".[dev]"
```

## Live demo on your computer
### Project 1 demo

1. Start the **vulnerable** version:
   ```powershell
   .\.venv\Scripts\python.exe -m project1_access_control.vulnerable.app
   ```
2. Open http://127.0.0.1:5000 and log in as `alice` with password `alice-pass`.
3. Change the address to http://127.0.0.1:5000/users/2. **Bob's email appears.**
4. Press Ctrl+C in the terminal, then start the **secure** version:
   ```powershell
   .\.venv\Scripts\python.exe -m project1_access_control.secure.app
   ```
5. Log in as Alice again and open http://127.0.0.1:5000/users/2. **You get "Not Found".**

### Project 2 demo

1. Start the app first and leave it running:
   ```powershell
   .\.venv\Scripts\python.exe -m p2_input_validation.vulnerable.app
   ```
2. Open http://127.0.0.1:5001 and follow the [project 2 steps](p2_input_validation/README.md#live-demo).

### Project 3 demo

1. Start the app first and leave it running:
   ```powershell
   .\.venv\Scripts\python.exe -m p3_file_upload.vulnerable.app
   ```
2. Open http://127.0.0.1:5003 and follow the [project 3 steps](p3_file_upload/README.md#live-demo).

### Project 4 demo

1. Start the app first and leave it running:
   ```powershell
   .\.venv\Scripts\python.exe -m p4_coupons.vulnerable.app
   ```
2. Open http://127.0.0.1:5005 and follow the [project 4 steps](p4_coupons/README.md#live-demo).

### Project 5 demo

1. Start the app first and leave it running:
   ```powershell
   .\.venv\Scripts\python.exe -m p5_password_reset.vulnerable.app
   ```
2. Open http://127.0.0.1:5007 and follow the [project 5 steps](p5_password_reset/README.md#live-demo).

### Projects 6 demos

Follow [project 6 steps](p6_logout/README.md#live-demo) 

### Project 7 demo
Follow the [project 7 steps](p7_api_security/README.md#live-demo).

## Browser says "refused to connect"?

Check that the app is still running in the terminal, the address starts with `http://`, and the port matches the one the terminal shows. If the app stopped, read the last error line.

## Run the tests

```powershell
.\.venv\Scripts\python.exe -m pytest -v
```

These are learning examples, not production-ready code.
