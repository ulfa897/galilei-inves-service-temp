import os
import sys
import stackprinter
import inspect

from string import Template
from pathlib import Path
from loguru import logger
from loguru._defaults import LOGURU_FORMAT

from configs import app_config


def reformat(record):
    if record['module'] == 'time_logger':
        frame = inspect.stack()[5 if record['line'] == 15 else 6]
        format_ = (Template("<green>{time:YYYY-MM-DD HH:mm:ss.SSS}</green> | "
                            "<level>TIME    </level> | "
                            "<cyan>${name}</cyan>:<cyan>${function}</cyan>:<cyan>${line}</cyan> - "
                            "<level>{message}</level>\n")
                   .substitute(name=".".join(Path(frame[1]).relative_to(os.getcwd()).parts),
                               function=frame[3],
                               line=frame[2]))

    else:
        format_ = LOGURU_FORMAT + "\n"

        if record["exception"] is not None:
            record["extra"]["stack"] = stackprinter.format(record["exception"])
            format_ += "{extra[stack]}\n"

    return format_


def configure_error_logger():
    logger.remove()
    logger.add(sys.stderr, level=app_config.log_level, format=reformat)
