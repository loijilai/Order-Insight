from fastapi import FastAPI, UploadFile, HTTPException, status
import os
import shutil
from pathlib import Path
from dotenv import load_dotenv
import re

from app.models import Order
from app.extractor import extract_data_from_pdf
from app.crud.orders import insert_order, fetch_order_by_id, fetch_all_orders

app = FastAPI()

load_dotenv()

BASE_DIR = Path(os.getenv("APP_ROOT"))

@app.get('/health')
def health_check():
    return {"status": "ok"}

@app.post("/uploadfile", response_model=Order)
async def upload_order(file: UploadFile):
    save_dir = os.path.join(BASE_DIR, "data", "raw")
    os.makedirs(save_dir, exist_ok=True)

    # Basic Validation: filename
    if(not file.filename.endswith(".pdf")):
        raise HTTPException(status.HTTP_400_BAD_REQUEST, "Invalid file type. Only .pdf is allowed.")
    pattern = re.compile(r"^order_\d+\.pdf$")
    if(not pattern.match(file.filename)):
        raise HTTPException(
            status.HTTP_400_BAD_REQUEST,
            "Filename must follow pattern order_xxxxx.pdf"
        )

    # Duplicate file
    save_file_path = os.path.join(save_dir, file.filename)
    if os.path.exists(save_file_path):
        raise HTTPException(
            status.HTTP_409_CONFLICT,
            f"File {file.filename} already exists"
        )

    with open(save_file_path, "wb") as save_file:
        shutil.copyfileobj(file.file, save_file)

    data:dict = extract_data_from_pdf(save_file_path)
    order:Order = insert_order(data)

    return order

@app.get("/orders/{order_id}", response_model=Order)
def get_order_by_id(order_id: int):
    return fetch_order_by_id(order_id)

@app.get("/orders", response_model=list[Order])
def list_orders():
    return fetch_all_orders()