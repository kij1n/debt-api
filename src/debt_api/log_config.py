import logging
import logging.handlers
from pathlib import Path

LOGS_DIR = Path(__file__).resolve().parents[2] / "logs"


def _custom_namer(default_name: str) -> str:
    # ".../api.log.2026-12-30" -> ".../api_2026-12-30.log"
    path = Path(default_name)
    date = path.suffix.lstrip(".")
    original = Path(path.stem)
    return str(path.with_name(f"{original.stem}_{date}{original.suffix}"))


def _get_formatter(datefmt: str) -> logging.Formatter:
    return logging.Formatter(
        "{asctime} - {levelname} - {name}:{lineno} - {message}",
        style="{",
        datefmt=datefmt,
    )


def _build_file_handler() -> logging.Handler:
    LOGS_DIR.mkdir(parents=True, exist_ok=True)
    handler = logging.handlers.TimedRotatingFileHandler(
        LOGS_DIR / "api.log", when="midnight", backupCount=30, encoding="utf-8"
    )
    handler.setLevel(logging.INFO)
    handler.namer = _custom_namer
    handler.setFormatter(_get_formatter("%H:%M:%S"))
    return handler


def _build_stream_handler() -> logging.Handler:
    handler = logging.StreamHandler()
    handler.setFormatter(_get_formatter("%m-%d %H:%M:%S"))
    return handler


def setup_logging(level: int = logging.INFO) -> None:
    logging.basicConfig(
        level=level,
        handlers=[_build_file_handler(), _build_stream_handler()],
        force=True,
    )
