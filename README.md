RecoMart — End-to-End Data Management Pipeline for Recommendation System

Overview
--------
This repository contains a small, modular data management pipeline for RecoMart (an example e-commerce recommender). The pipeline covers ingestion, validation, feature engineering, local feature storage, model training, and orchestration using Prefect.

Goals of this README
- Give a concise visual overview of how data flows through the project.
- Provide copy/paste PowerShell commands to set up, test, and run the pipeline locally.
- Describe the key components and where outputs are stored.
- Provide quick troubleshooting steps for common issues.

Architecture & data flow (visual)
---------------------------------
The pipeline is intentionally small and linear for clarity. Here's an ASCII view to help you visualize it:

  [data/sample CSVs]
         │
         ▼
    ingest_samples()   (src/data/ingest.py)
    -> writes parquet into data/raw/
         │
         ▼
    validate_all()     (src/data/validate.py)
    -> checks schemas (pandera) and data integrity
         │
         ▼
    feature builders   (src/transform/features.py)
    -> writes features to data/features/ and interaction matrix to data/processed/
         │
         ▼
    SimpleFeatureStore  (src/store/feature_store.py)
    -> persists feature parquet files under data/features/
         │
         ▼
    train_simple_ranking() (src/models/train.py)
    -> reads interaction matrix, trains LightGBM, persists model to artifacts/

Orchestration:
- The Prefect flow that wires these steps together lives in `flows/orchestrate_flow.py`.
- A helper script `scripts/run_local.py` can start a local Prefect Orion server (optionally on a fixed port) and execute the flow.

Key components (files)
- src/data/ingest.py — ingest sample CSVs into `data/raw/` as parquet files.
- src/data/validate.py — validate raw tables against pandera schemas.
- src/transform/features.py — build user/item features and the interaction matrix; writes to `data/features/` and `data/processed/`.
- src/store/feature_store.py — tiny wrapper for persisting/loading parquet features.
- src/models/train.py — trains a simple LightGBM regression model and saves to `artifacts/`.
- flows/orchestrate_flow.py — Prefect flow that runs the pipeline tasks end-to-end.
- scripts/run_local.py — helper to run the flow locally. Supports `--port` to request a fixed Prefect server port.

Where outputs land
- data/raw/          — ingested parquet copies of sample CSVs
- data/processed/    — interaction_matrix.parquet (used for training)
- data/features/     — user_features.parquet, item_features.parquet
- artifacts/         — trained model pickle(s) (e.g., lgb_model_<timestamp>.pkl)
- runs/              — (reserved for run artifacts/metadata if used)

Quickstart — run from PowerShell (Windows)
-----------------------------------------
Open PowerShell, change to the project root, then run:

```powershell
Set-Location -Path 'C:\Users\manve\IdeaProjects\DataManagemnentAssignment'
python -m venv .venv
Set-ExecutionPolicy -Scope Process -ExecutionPolicy Bypass
.\.venv\Scripts\Activate.ps1
python -m pip install --upgrade pip setuptools wheel
python -m pip install -r requirements.txt
# make `src/` importable for this shell session (temporary):
$env:PYTHONPATH = "$PWD\src;$PWD"
```

Run the test suite:

```powershell
pytest -q -vv
```

Run the full pipeline (with optional fixed Prefect port):

```powershell
# Fixed port (example 8282):
python .\scripts\run_local.py --port 8282

# Or let the helper start a temporary local server (no fixed port):
python .\scripts\run_local.py
```

If you prefer to start Prefect yourself (recommended for debugging):

```powershell
# In one terminal (keep it running):
prefect orion start --no-ui --host 127.0.0.1 --port 8282

# In another terminal (after setting the API url):
$env:PREFECT_ORION_API_URL = 'http://127.0.0.1:8282'
python .\scripts\run_local.py
```

Notes on the `--port` behavior
- The helper will try to start `prefect orion start` on the requested port and wait briefly until the port is accepting connections.
- If the `prefect` CLI is not installed, or if the CLI exits quickly, the helper prints diagnostics and falls back to Prefect's temporary-server mode.
- For deterministic runs, starting the server manually (as shown above) is the most reliable approach.

Troubleshooting (quick reference)
---------------------------------
- Virtualenv activation fails (script blocked by policy):
  - Run: `Set-ExecutionPolicy -Scope Process -ExecutionPolicy Bypass; .\.venv\Scripts\Activate.ps1`

- Tests or imports fail with ModuleNotFoundError for your `src` modules:
  - Either set PYTHONPATH for the session (see Quickstart) or install the project editable if you add packaging files.
  - Example: `$env:PYTHONPATH = "$PWD\src;$PWD"`

- Pandera schema error for timestamps (e.g., `datetime64[ns, UTC]`):
  - The project coerces timezone-aware timestamps to naive UTC datetimes before validation. If you face similar issues when adding new data, ensure timestamps are parsed with `pd.to_datetime(..., utc=True)` and/or localized/converted to UTC then `.tz_localize(None)` so the dtype is `datetime64[ns]`.

- LightGBM `train()` TypeError about `early_stopping_rounds`:
  - The training code uses callbacks (early stopping + log suppression) for compatibility. If you pin LightGBM versions, validate that the callback API is available.

- Prefect server/port problems:
  - If `--port` fails because the CLI is missing, install Prefect in the venv: `python -m pip install 'prefect>=2'`.
  - If the port is already in use, pick another port or stop the conflicting service.

- Parquet read/write issues:
  - Ensure `pyarrow` or `fastparquet` is installed. Example: `python -m pip install pyarrow fastparquet`.
  - You can pass an explicit engine in code (e.g., `pd.read_parquet(path, engine='pyarrow')`) if needed.

Developer tips
--------------
- Tests run from the project root with PYTHONPATH pointing at `src/`.
- If you change config values, they're loaded from `config/config.yml` via `src/config.py`.
- The project uses a tiny `SimpleFeatureStore` (under `src/store/`) that reads/writes parquet files under the features directory.

Next steps & ideas
- Add a small diagram image in docs/ and reference it from README for better visualization.
- Add unit tests that explicitly check timestamp parsing behavior and Prefect-runner port handling.
- Pin dependencies in `requirements.txt` when you want deterministic environments.
-Docker Compose (reproducible Prefect server)
------------------------------------------
If you want a deterministic Prefect Orion server bound to a fixed port (recommended for local development), use the supplied `docker-compose.yml` which runs Postgres + Prefect Orion and exposes the API on port 8282.

1) Start the stack:

```powershell
docker compose up -d
```

2) Wait until the Prefect service is up (check logs):

```powershell
docker compose logs -f prefect
```

3) In another terminal, run the flow pointing to the dockerized server:

```powershell
#$env:PREFECT_ORION_API_URL = 'http://127.0.0.1:8282'
python .\scripts\run_local.py --port 8282
```

4) To stop the stack:

```powershell
docker compose down
```

This approach avoids system `prefect` CLI version mismatches and makes the fixed-port scenario reproducible.

Contact
-------
If you want me to: (a) add a small diagram image to the repo, (b) add a timestamp unit test, or (c) pin dependency versions, tell me which and I'll make the change and run tests.
