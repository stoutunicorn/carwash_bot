import os
import subprocess
import sys
from typing import NoReturn

import uvicorn

from app.config.logging import setup_logging
from app.config.settings import get_settings


def _run_web() -> None:
    settings = get_settings()
    uvicorn.run(
        "app.web.api:app",
        host="0.0.0.0",
        port=8000,
        log_config=None,
        proxy_headers=True,
    )


def _run_bot() -> None:
    from app.bot.bot import run_bot

    run_bot()


def _run_worker() -> NoReturn:
    # Wrapper to keep single entrypoint. In docker-compose worker uses this.
    cmd = [
        sys.executable,
        "-m",
        "celery",
        "-A",
        "app.tasks.celery_app:celery_app",
        "worker",
        "-l",
        "INFO",
        "--concurrency=1",
    ]
    os.execvp(cmd[0], cmd)  # noqa: S606


def main() -> None:
    setup_logging()
    settings = get_settings()
    run_mode = settings.RUN_MODE

    if run_mode == "web":
        _run_web()
    elif run_mode == "bot":
        _run_bot()
    elif run_mode == "worker":
        _run_worker()
    else:
        raise SystemExit(f"Unknown RUN_MODE={run_mode!r}")


if __name__ == "__main__":
    main()
