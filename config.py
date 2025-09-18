from dotenv import load_dotenv
import os

load_dotenv()

APP_ROOT = os.getenv("APP_ROOT")
DATABASE_URL = os.getenv("DATABASE_URL")
BACKEND_URL = os.getenv("BACKEND_URL")
SAMPLE_PDF_URL = os.getenv("SAMPLE_PDF_URL")