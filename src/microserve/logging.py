"""Structured logging with structlog: JSON lines for machines, console output for humans."""

import structlog
from structlog.typing import FilteringBoundLogger, Processor


def configure_logging(level: str, json: bool) -> None:
    """Configure structlog once at startup. Messages below `level` are dropped."""
    renderer: Processor = (
        structlog.processors.JSONRenderer() if json else structlog.dev.ConsoleRenderer()
    )
    structlog.configure(
        processors=[
            structlog.contextvars.merge_contextvars,
            structlog.processors.add_log_level,
            structlog.processors.TimeStamper(fmt="iso"),
            renderer,
        ],
        wrapper_class=structlog.make_filtering_bound_logger(level),
    )


def get_logger(name: str | None = None) -> FilteringBoundLogger:
    """Return a logger; if `name` is given, every line it writes carries `"logger": name`."""
    logger: FilteringBoundLogger = structlog.get_logger()
    return logger.bind(logger=name) if name else logger
