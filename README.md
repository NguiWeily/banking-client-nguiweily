# Julius Baer Side Quest — Python Submission (Winning-style)

## Summary
Modernized Python client to interact with the mock Julius Baer core-banking API.
Focus: clear architecture, robust error handling, config-by-env, retries, logging,
simple CLI, unit tests, and a Dockerfile for deployment.

## Features
- `transfer_client.py`: modern HTTP client using `httpx` with timeouts, retries & structured exceptions.
- `cli.py`: user-friendly CLI to perform transfers (`--from`, `--to`, `--amount`).
- Logging, input validation, and clear JSON output to aid judges.
- Unit tests using `pytest` (tests can be run against a running mock server).
- `Dockerfile` for containerization.

## Quickstart (assumes server at http://localhost:8123)
```bash
# create virtualenv
python -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt

# run a transfer
export SIDEQUEST_SERVER=http://localhost:8123
export SIDEQUEST_API_KEY="demo-key"   # optional depending on server setup
python cli.py transfer --from ACC1000 --to ACC1001 --amount 100.00

# run tests
pytest -q
```

## Design notes
- Uses `httpx` for modern HTTP client and async-capable code paths.
- Retries use exponential backoff; all network operations have timeouts.
- CLI returns machine-readable JSON and exit codes for easy automation.
- Environment-based config with sensible defaults.

## Files
- `transfer_client.py` — main client implementation
- `cli.py` — command-line interface
- `tests/test_transfer.py` — unit tests (with HTTP mocking)
- `Dockerfile` — containerization
- `requirements.txt` — minimal dependencies
