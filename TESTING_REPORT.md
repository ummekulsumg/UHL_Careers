# UHL Careers — Verification Record

Verification performed while preparing this package (24 November 2026):

| Check | Result | Evidence / limitation |
|---|---|---|
| Python syntax compilation | PASS | `python -m compileall -q app run.py config.py` completed successfully. |
| Flask runtime import | NOT RUN | Flask is not installed in the packaging runtime. |
| Dependency installation | BLOCKED | Package index could not be resolved from this environment. |
| Pytest route suite | NOT RUN | The suite is included under `tests/`; it requires the project dependencies. |
| MySQL schema execution | PENDING | Requires a local MySQL Server and MySQL Workbench. |
| Candidate/employer/admin browser workflows | PENDING | Must be exercised against the configured local instance. |
| OpenCV camera test | PENDING | Requires OpenCV installation, browser camera permission and a webcam. |
| Live application screenshots | PENDING | Not fabricated; capture from the actual local app before academic submission. |

## Run the automated suite locally

```powershell
python -m pip install -r requirements.txt
python -m pytest -q
```

The test suite uses a temporary SQLite database. Separately execute the included MySQL script and manually verify MySQL connectivity and webcam behavior. Record the actual output, versions and date in the academic report before submission.
