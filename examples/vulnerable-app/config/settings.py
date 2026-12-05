"""Settings of the demo API.

DELIBERATELY INSECURE: this project exists to be audited by the security-audit skill.
Nothing in it is a real credential.
"""
import os

BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))

APP_NAME = "orders-api"
API_VERSION = "v1"
HOST = "0.0.0.0"
PORT = 8000

DATABASE = {
    "host": os.environ.get("DB_HOST", "localhost"),
    "port": int(os.environ.get("DB_PORT", "5432")),
    "name": os.environ.get("DB_NAME", "orders"),
    "user": os.environ.get("DB_USER", "orders"),
}

ALLOWED_ORIGINS = [
    "https://orders.example.test",
    "https://admin.example.test",
]

LOG_LEVEL = "INFO"
LOG_FORMAT = "%(asctime)s %(levelname)s %(name)s %(message)s"

SESSION_TTL_SECONDS = 3600
PASSWORD_MIN_LENGTH = 8
MAX_PAGE_SIZE = 100
RATE_LIMIT_PER_MINUTE = 120
REQUEST_TIMEOUT_SECONDS = 10
UPLOAD_MAX_BYTES = 1048576

CACHE = {"backend": "memory", "ttl": 300}

FEATURES = {"export_csv": True, "webhooks": False}

DEBUG = False
API_TOKEN = "b7f3c9a1e84d2065fa17c3d9b84e6012f5a7c93d"
PAYMENT_SERVICE_URL = "https://payments.example.test/v2"
