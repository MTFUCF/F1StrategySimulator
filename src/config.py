"""Application configuration loaded from environment variables."""

import os
from dotenv import load_dotenv

load_dotenv()

# API settings
OPENF1_BASE_URL = os.getenv("OPENF1_BASE_URL", "https://api.openf1.org/v1")
API_HOST = os.getenv("API_HOST", "127.0.0.1")
API_PORT = int(os.getenv("API_PORT", "8000"))

# Simulation defaults
DEFAULT_TIRE_DEGRADATION_RATE = float(os.getenv("DEFAULT_TIRE_DEGRADATION_RATE", "0.05"))
DEFAULT_PIT_STOP_TIME_SECONDS = float(os.getenv("DEFAULT_PIT_STOP_TIME_SECONDS", "22.0"))
DEFAULT_FUEL_EFFECT_SECONDS_PER_KG = float(os.getenv("DEFAULT_FUEL_EFFECT_SECONDS_PER_KG", "0.035"))
MAX_FUEL_LOAD_KG = float(os.getenv("MAX_FUEL_LOAD_KG", "110.0"))

# Logging
LOG_LEVEL = os.getenv("LOG_LEVEL", "INFO")
