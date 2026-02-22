Opencode FastAPI Runner

Simple FastAPI server that calls the OpenCode CLI and returns the output.

## Prereqs
- OpenCode CLI installed and authenticated. See https://opencode.ai/docs/cli/.
- Python 3.11+

## Setup
```bash
python -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
```

## Run
```bash
uvicorn main:app --reload --port 8000
```

## Usage
```bash
curl -X POST http://localhost:8000/run \
  -H "Content-Type: application/json" \
  -d '{"prompt":"Explain how closures work in JavaScript"}'
```

Response:
```json
{
  "exit_code": 0,
  "stdout": "...",
  "stderr": "",
  "duration_seconds": 1.23
}
```

## Notes
- The API is synchronous and blocks until the CLI returns.
- If you want faster repeated calls, run `opencode serve` and use `opencode run --attach` in `main.py`.
