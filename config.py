import os
from pathlib import Path
from dotenv import load_dotenv

load_dotenv(dotenv_path=Path(__file__).parent / ".env", override=True)

ANTHROPIC_API_KEY = os.environ["ANTHROPIC_API_KEY"]
FIRECRAWL_API_KEY = os.environ["FIRECRAWL_API_KEY"]
GOOGLE_API_KEY = os.environ["GOOGLE_API_KEY"]
WAVESPEED_API_KEY = os.environ["WAVESPEED_API_KEY"]
VERCEL_TOKEN = os.environ["VERCEL_TOKEN"]

OUTPUT_DIR = os.path.join(os.path.dirname(__file__), "output")
MODULES_DIR = os.path.join(os.path.dirname(__file__), "modules")
