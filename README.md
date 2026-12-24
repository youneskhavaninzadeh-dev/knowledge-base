# Knowledge Base

Persian (RTL) organisational knowledge base: articles, tags, full-text search, versioning, quality scores and feedback.

```powershell
.\run.ps1                                        # http://127.0.0.1:8000
.\.venv\Scripts\python manage.py test tests      # unit tests
.\.venv\Scripts\python manage.py test e2e        # end-to-end (needs Edge, or set E2E_BROWSER=chrome)
```

The UI uses the IRANYekan font, which is proprietary and therefore not in this repository. With your own licence, copy `IRANYekanRegular.ttf`, `IRANYekanBold.ttf` and `IRANYekanBlack.ttf` into `static/fonts/`.

On Windows you can also double-click `run-unit-tests.bat` or `run-e2e-tests.bat`.

Work report: `REPORT.txt`. E2E scenarios: `docs/E2E_SCENARIOS.txt`.
