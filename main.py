from __future__ import annotations

import asyncio
import os
import re
import time
from typing import Optional

from fastapi import FastAPI, HTTPException
from pydantic import BaseModel, Field

_ANSI_RE = re.compile(r'\x1b\[[0-9;]*[mGKHF]')
_SEM = asyncio.Semaphore(int(os.getenv("MAX_CONCURRENT", "8")))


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
async def run_opencode(request: RunRequest) -> RunResponse:
    start = time.monotonic()
    async with _SEM:
        try:
            proc = await asyncio.create_subprocess_exec(
                "opencode", "run", request.prompt,
                stdout=asyncio.subprocess.PIPE,
                stderr=asyncio.subprocess.PIPE,
            )
            try:
                stdout_b, stderr_b = await asyncio.wait_for(
                    proc.communicate(), timeout=request.timeout_seconds
                )
            except asyncio.TimeoutError:
                proc.kill()
                await proc.communicate()
                duration = time.monotonic() - start
                raise HTTPException(
                    status_code=504,
                    detail=f"OpenCode CLI timed out after {duration:.2f}s.",
                )
        except FileNotFoundError as exc:
            raise HTTPException(
                status_code=500,
                detail="OpenCode CLI not found in PATH. Install it first.",
            ) from exc

    duration = time.monotonic() - start
    return RunResponse(
        exit_code=proc.returncode,
        stdout=stdout_b.decode(errors="replace").strip(),
        stderr=_ANSI_RE.sub("", stderr_b.decode(errors="replace").strip()),
        duration_seconds=round(duration, 3),
    )
