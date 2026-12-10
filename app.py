"""Entrypoint for Vercel, which looks for a FastAPI `app` in a root app.py."""
from jobfeed.api import app

__all__ = ["app"]
