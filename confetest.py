"""Ensure SECRET_KEY / DEBUG / ALLOWED_HOSTS exist before Django settings load."""

import os

os.environ.setdefault("SECRET_KEY", "test-secret-key-not-for-prod")
os.environ.setdefault("DEBUG", "True")
os.environ.setdefault("ALLOWED_HOSTS", "localhost,127.0.0.1,testserver")