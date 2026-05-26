# utils.py
# This file contains small helper functions used in the project.

import logging
import os
from datetime import datetime


def setup_logging():
    # Create logs folder if it is missing.
    if not os.path.exists("logs"):
        os.makedirs("logs")

    # Configure logging to save messages in logs/activity.log.
    logging.basicConfig(
        filename="logs/activity.log",
        level=logging.INFO,
        format="%(asctime)s - %(levelname)s - %(message)s"
    )


def get_current_time():
    # Return current date and time as a simple string.
    return datetime.now().strftime("%Y-%m-%d %H:%M:%S")


def write_log(message):
    # Save message in the activity.log file and also print it for debugging.
    logging.info(message)
    print(message)


def limit_risk_score(score):
    # Risk score should not go above 100.
    if score > 100:
        return 100

    return score
