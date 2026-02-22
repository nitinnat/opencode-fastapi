from __future__ import annotations

import subprocess
import time
from typing import Optional

from fastapi import FastAPI, HTTPException
from pydantic import BaseModel, Field


class RunRequest(BaseModel):
    prompt: str = Field(..., min_length=1)
    timeout_seconds: Optional[float] = Field(60, gt=0, le=600)


class RunResponse(BaseModel):
    exit_code: int
    stdout: str
    stderr: str
    duration_seconds: float


app = FastAPI(title="OpenCode CLI Runner")


@app.post("/run", response_model=RunResponse)
def run_opencode(request: RunRequest) -> RunResponse:
    start = time.monotonic()
    command = ["opencode", "run", request.prompt]

    try:
        completed = subprocess.run(
            command,
            capture_output=True,
            text=True,
            timeout=request.timeout_seconds,
        )
    except FileNotFoundError as exc:
        raise HTTPException(
            status_code=500,
            detail="OpenCode CLI not found in PATH. Install it first.",
        ) from exc
    except subprocess.TimeoutExpired as exc:
        duration = time.monotonic() - start
        raise HTTPException(
            status_code=504,
            detail=f"OpenCode CLI timed out after {duration:.2f}s.",
        ) from exc

    duration = time.monotonic() - start
    return RunResponse(
        exit_code=completed.returncode,
        stdout=completed.stdout.strip(),
        stderr=completed.stderr.strip(),
        duration_seconds=round(duration, 3),
    )
