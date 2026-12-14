import logging

import structlog
from structlog.processors import CallsiteParameter, CallsiteParameterAdder

from backend.core.config import settings

log = structlog.get_logger()


def configure_logging() -> None:
    logging.basicConfig(level=settings.logging.level, format="%(message)s")

    # JSON is best for log aggregators, but hard to read by eye. In dev, render
    # colorized key=value text instead so console output stays human-friendly.
    renderer = (
        structlog.dev.ConsoleRenderer()
        if settings.mode == "dev"
        else structlog.processors.JSONRenderer()
    )

    structlog.configure(
        processors=[
            structlog.contextvars.merge_contextvars,
            structlog.processors.add_log_level,
            structlog.processors.TimeStamper(fmt="iso"),
            CallsiteParameterAdder(
                {
                    CallsiteParameter.MODULE,
                    CallsiteParameter.FUNC_NAME,
                    CallsiteParameter.LINENO,
                    CallsiteParameter.FILENAME,
                }
            ),
            structlog.processors.StackInfoRenderer(),
            # Turns exc_info=... into a readable traceback string before rendering,
            # instead of the renderer failing on (or flattening) a raw exception object.
            structlog.processors.format_exc_info,
            renderer,
        ],
        wrapper_class=structlog.make_filtering_bound_logger(
            logging.getLevelName(settings.logging.level)
        ),
        logger_factory=structlog.PrintLoggerFactory(),
        cache_logger_on_first_use=True,
    )
