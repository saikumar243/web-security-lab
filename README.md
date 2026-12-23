# web-security-lab

Small web apps that show common security bugs and how to fix them.
Built with Python, Flask, SQLite and pytest.

> **Warning:** everything in a `vulnerable/` folder is insecure on purpose.
> Run it only on your own computer. **Never deploy it.**

| # | Project | Status |
|---|---------|--------|
| 1 | [Access control](project1_access_control/) | Done |
| 2 | Input validation (SQL injection, XSS, bad form data) | Planned |
| 3 | Safe file upload | Planned |
| 4 | Shopping coupons | Planned |
| 5 | Password reset | Planned |

## Run the tests (Windows PowerShell)

```powershell
py -m venv .venv
.\.venv\Scripts\python.exe -m pip install -e ".[dev]"
.\.venv\Scripts\python.exe -m pytest -v
```

These are learning examples, not production-ready code.
