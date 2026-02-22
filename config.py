"""Application configuration."""
import os

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
DATA_DIR = os.path.join(BASE_DIR, "data")
MAX_EMAIL_LENGTH = 100_000
MIN_EMAIL_LENGTH = 1
