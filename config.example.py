"""Copy to config.py (git-ignored), or just set environment variables.
Environment variables take priority, so the same file works locally and in Docker."""
import os

FORTIGATE_IP   = os.getenv("FORTIGATE_IP", "YOUR_FORTIGATE_IP_ADDRESS")  # preferably a static IP
API_TOKEN      = os.getenv("API_TOKEN", "YOUR_FORTIGATE_API_TOKEN")
MISTRAL_API_KEY = os.getenv("MISTRAL_API_KEY", "YOUR_MISTRAL_API_KEY")
VERIFY_SSL     = os.getenv("VERIFY_SSL", "false").lower() == "true"       # set true in production
