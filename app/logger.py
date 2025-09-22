from pythonjsonlogger import jsonlogger
import logging
import sys

def setup_logging(config):
    level = getattr(logging, config.logging.get("level", "INFO").upper())
    handlers = []

    # Include module, filename, line number, etc. in JSON
    log_fields = [
        "asctime", "levelname", "name", "module", "funcName", "lineno", "message"
    ]
    formatter = jsonlogger.JsonFormatter(' '.join(f'%({f})s' for f in log_fields))

    if config.logging.get("console_log", True):
        console_handler = logging.StreamHandler(sys.stdout)
        console_handler.setFormatter(formatter)
        handlers.append(console_handler)

    logging.basicConfig(level=level, handlers=handlers, force=True)
    logger = logging.getLogger("ceventops")

    return logger