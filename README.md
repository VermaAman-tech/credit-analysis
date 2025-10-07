# Credit Analysis App — Gradio Prototype

**One-line:** A modular, phone-first prototype that runs multiple independent credit-analysis modules locally (or on-device) and aggregates their outputs to produce explainable credit metrics and recommendations. Uses Gradio for a developer-facing GUI; each analysis is a standalone Python module callable from `main.py`.

---

## Goals (short)

* Build modular analysis scripts that are independently runnable and testable.
* Provide a Gradio GUI with a left pane listing analysis tools and a main pane for inputs/results.
* Keep processing local for privacy — CSV bank statements, invoices, manual inputs.
* Produce a single aggregated JSON output of metrics, scores, and human-readable explanations that can be sent to the bank/NBFC.

---

## Project structure (recommended)

```
credit-analysis-app/
├── README.md
├── pyproject.toml / requirements.txt
├── .env.example
├── .gitignore
├── data/                      # sample CSVs, test fixtures (not real PII)
├── notebooks/                 # exploratory notebooks (optional)
├── src/
│   ├── app/                   # Gradio app and UI glue
│   │   ├── gradio_app.py      # launches local Gradio app
│   │   └── ui_components.py   # reusable UI helpers
│   ├── analyses/              # collection of analysis modules
│   │   ├── __init__.py
│   │   ├── base.py            # base interfaces and helpers
│   │   ├── cashflow.py        # example module
│   │   ├── invoices.py        # invoice-analysis
│   │   ├── fraud.py           # anomaly detection
│   │   └── purpose_fit.py     # purpose-to-product recommender
│   ├── orchestrator/          # main runner that calls modules
│   │   ├── main.py            # orchestrates analyses -> aggregate
│   │   └── loader.py          # dynamic module loader
│   ├── llm/                   # adapters for LLM APIs (optional)
│   │   ├── adapter.py         # wrapper (OpenAI/Anthropic/others)
│   │   └── explainers.py      # templates + prompt handling
│   ├── utils/                 # utilities (parsers, validators)
│   │   ├── csv_parser.py
│   │   ├── file_utils.py
│   │   └── security.py        # hashing, PII helpers
│   └── schemas/               # pydantic models / JSON schemas
│       ├── input_schema.py
│       └── output_schema.py
├── tests/
│   ├── unit/
│   └── integration/
└── examples/
    ├── sample_statement.csv
    └── sample_output.json
```

---

## How each analysis module should be written (interface)

All modules must follow the same minimal interface so `orchestrator/main.py` can import and run them uniformly.

**module contract (python):**

```python
# src/analyses/base.py
from typing import Dict, Any

class AnalysisResult(TypedDict):
    metrics: Dict[str, float]
    scores: Dict[str, float]
    explanations: List[str]
    status: str  # 'ok' or 'error'
    errors: Optional[List[str]]


# Each analysis module must expose:
# - `def process(input_data: Dict[str, Any]) -> AnalysisResult`
# - `if __name__ == '__main__':` block parsing CLI args (input/output files)
```

**Example module template (cashflow.py)**

```python
# src/analyses/cashflow.py
from analyses.base import AnalysisResult

def process(input_data: dict) -> AnalysisResult:
    # 1) validate input
    # 2) compute metrics
    # 3) return structured result
    return {
        'metrics': {'avg_monthly_inflow': 10000.0, 'volatility': 0.2},
        'scores': {'cashflow_score': 0.76},
        'explanations': ['Avg inflow healthy vs requested loan amount'],
        'status': 'ok',
        'errors': None,
    }

if __name__ == '__main__':
    # CLI: python -m src.analyses.cashflow --input sample.csv --output out.json
    pass
```

---

## Orchestrator & Aggregation

`src/orchestrator/main.py` will:

1. Load user inputs (CSV path, manual fields) and canonicalize them via `schemas/input_schema.py`.
2. Discover which analysis modules are enabled (config file or flags).
3. For each module, call `module.process(input_data)` with a timeout & retries.
4. Collect `AnalysisResult`s and merge into one `AggregatedOutput` (see output schema).
5. Optionally call an LLM explainer with the aggregated text (via `src/llm/adapter.py`) to generate a human-readable summary.
6. Save aggregated JSON and show results in Gradio UI (or print to console).

Concurrency: run independent modules in parallel using `concurrent.futures.ThreadPoolExecutor` (I/O bound) or `ProcessPoolExecutor` for CPU-heavy work. Always use timeouts and fail-open flags so one failing module does not block everything.

---

## Output JSON schema (suggested)

```json
{
  "meta": {"run_id": "uuid", "timestamp": "ISO8601", "modules_run": ["cashflow","invoices"]},
  "applicant": {"id_hash": "sha256", "consent": true},
  "results": {
      "cashflow": {"metrics": {...}, "scores": {...}, "explanations": [...], "status": "ok"},
      "invoices": {...}
  },
  "aggregate": {
      "final_score": 0.74,
      "recommended_product": "working_capital",
      "recommended_rate_pct": 14.5,
      "usage_compliance_pct": 87.0
  }
}
```

Use `pydantic` models in `src/schemas` to validate and serialize this.

---

## Recommended metrics to compute (short definitions)

* `avg_monthly_inflow`: mean monthly credits.
* `avg_monthly_outflow`: mean monthly debits.
* `net_cashflow`: inflow - outflow per month.
* `volatility`: standard deviation of daily balance / mean balance.
* `negative_balance_days`: count of days with balance < 0.
* `inflow_concentration`: percent of inflow from top-3 buyers.
* `invoice_ageing_avg`: average days to receive payment.
* `dscr_proxy`: approximation of debt service coverage (inflow / requested EMI).
* `purpose_fit_score`: similarity between declared purpose and actual expense tags.
* `usage_compliance_pct`: fraction of disbursed amount matched to allowed categories.
* `fraud_anomaly_score`: anomaly probability from statistical detector.

---

## Gradio UI (developer-focused)

* Left pane: checklist of available analysis modules (toggle on/off).
* Middle/Main: dynamic input forms (file upload for CSV, numeric & categorical inputs required by selected modules).
* Right pane: aggregated JSON viewer + human-readable summary + downloadable `sample_output.json`.

Keep the Gradio app thin: it should only handle UI + call `orchestrator/main.py` functions. Avoid embedding heavy logic inside the UI code.

---

## LLM / API integration (optional but recommended for explainability)

* Keep an `llm/adapter.py` class that exposes a single method `explain(aggregated_output: dict) -> str`.
* Inject API keys through environment (`.env`) not checked-in to git.
* Do **not** send raw PII. Use hashed IDs and redact sensitive fields before sending to third-party LLMs.
* Use `tenacity` for safe retries and rate-limit handling.

.env variables (example):

```
OPENAI_API_KEY=sk-xxx
LOG_LEVEL=INFO
MAX_MODULE_TIMEOUT=30
```

---

## Development guidelines

* Python >= 3.10. Use `pyproject.toml` with pinned deps for reproducibility.
* Type hints and `pydantic` for input/output validation.
* Keep functions small and pure where possible so they are individually testable.
* Logging: `structlog` or standard `logging` with JSON output for easier parsing.
* Tests: `pytest` for unit tests and `tox` for matrix testing.
* Linting: `ruff` or `flake8` + `black` for formatting.

---

## Security & privacy quick rules

* Never commit `.env` or real CSVs with PII. Use `data/sample_*` that are anonymized.
* Hash identifiers (sha256 with salt) before persisting or sending out.
* Default behavior: all processing happens locally on the device. If remote APIs are used, ask explicit consent.
* Logs must avoid full account numbers, Aadhaar numbers, etc.
* If you later add sharing to banks, store signed consent receipts and an audit trail.

---

## How to run (dev)

1. Create venv + install deps: `python -m venv .venv && source .venv/bin/activate && pip install -r requirements.txt`
2. Copy `.env.example` -> `.env` and set your `OPENAI_API_KEY` (if used).
3. Run a single module as smoke test: `python -m src.analyses.cashflow --input examples/sample_statement.csv --output examples/out_cashflow.json`
4. Run orchestrator locally: `python -m src.orchestrator.main --input examples/sample_statement.csv --output examples/agg.json`
5. Start Gradio UI: `python -m src.app.gradio_app` and open [http://localhost:7860](http://localhost:7860)

---

## Testing & CI

* Add unit tests for each module's `process()` function with small deterministic fixtures.
* Integration test: run `orchestrator.main` on `examples/sample_statement.csv` and assert expected keys in aggregated output.
* In CI: run linter, tests, and a smoke-run of the Gradio app that just builds the interface.

---

## Next steps (after prototype)

* Add an account-aggregator connector for automated statements.
* Add a secure bank/partner export (signed JSON over HTTPS) and auditability.
* Replace simple scorecards with explainable ML models (LightGBM + SHAP) and add model-monitoring hooks.
* Build simple field-agent mobile client (React Native) for offline data capture.

---

## Appendix: small code-style checklist

* All modules export `process(input_data: dict) -> dict`.
* Single responsibility per module.
* All inputs validated with `pydantic` models.
* Tests cover happy & sad paths.
* Timeouts and error handling for every external call.

---

If you want, I can now:

* generate `pyproject.toml` / `requirements.txt` and a starter `cashflow.py` and `main.py` template **inside the repo**, or
* produce the full Gradio UI file `gradio_app.py` wired to the orchestrator.

Pick one and I’ll generate the files next.
