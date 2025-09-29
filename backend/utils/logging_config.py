# backend/utils/logging_config.py
"""
Standardized logging setup for the application.
"""

import logging
import sys

def setup_logging():
    """
    Configures the root logger for consistent output.
    Logs to stdout with a specific format.
    """
    logging.basicConfig(
        level=logging.INFO,
        format="%(asctime)s - %(levelname)s - %(name)s - %(message)s",
        stream=sys.stdout,
    )
    logging.getLogger("livekit").setLevel(logging.WARNING)
    logging.getLogger("websockets").setLevel(logging.WARNING)
    logging.info("Logging configured.")
