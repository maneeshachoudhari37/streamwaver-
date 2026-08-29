import csv
import os
import time
import uuid
import psutil
from fastapi import FastAPI, UploadFile, File, HTTPException
from fastapi.responses import FileResponse
from fastapi.staticfiles import StaticFiles

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
UPLOAD_DIR = os.path.join(BASE_DIR, "uploads")
STATIC_DIR = os.path.join(BASE_DIR, "static")
os.makedirs(UPLOAD_DIR, exist_ok=True)

app = FastAPI(title="StreamWeaver")
app.mount("/static", StaticFiles(directory=STATIC_DIR), name="static")

datasets = {}

def memory_mb():
    return psutil.Process(os.getpid()).memory_info().rss / (1024 * 1024)

def read_preview(path, limit=1000):
    rows = []
    headers = []
    with open(path, "r", encoding="utf-8-sig", newline="") as f:
        reader = csv.DictReader(f)
        headers = reader.fieldnames or []
        for i, row in enumerate(reader):
            if i >= limit:
                break
            rows.append(row)
    return headers, rows

def process_csv(path):
    start_memory = memory_mb()
    peak_memory = start_memory
    row_count = 0
    headers = []

    with open(path, "r", encoding="utf-8-sig", newline="") as f:
        reader = csv.DictReader(f)
        headers = reader.fieldnames or []
        for row in reader:
            row_count += 1
            current = memory_mb()
            peak_memory = max(peak_memory, current)

    return row_count, headers, peak_memory

@app.get("/")
def home():
    return FileResponse(os.path.join(STATIC_DIR, "index.html"))

@app.post("/api/upload")
async def upload_dataset(file: UploadFile = File(...)):
    if not file.filename.lower().endswith(".csv"):
        raise HTTPException(status_code=400, detail="Only CSV files are supported.")

    dataset_id = str(uuid.uuid4())
    safe_name = os.path.basename(file.filename)
    path = os.path.join(UPLOAD_DIR, f"{dataset_id}_{safe_name}")

    with open(path, "wb") as out:
        while True:
            chunk = await file.read(1024 * 1024)
            if not chunk:
                break
            out.write(chunk)

    file_size = os.path.getsize(path)
    started = time.time()

    rows, headers, peak = process_csv(path)
    preview_headers, preview = read_preview(path, 1000)

    datasets[dataset_id] = {
        "id": dataset_id,
        "filename": safe_name,
        "path": path,
        "rows": rows,
        "headers": headers,
        "preview": preview,
        "status": "completed",
        "file_size_mb": round(file_size / (1024 * 1024), 2),
        "peak_rss_mb": round(peak, 2),
        "heap_used_mb": round(memory_mb(), 2),
        "external_mb": 0.0,
        "duration": round(time.time() - started, 2),
    }

    return datasets[dataset_id]

@app.get("/api/dataset/{dataset_id}")
def get_dataset(dataset_id: str):
    if dataset_id not in datasets:
        raise HTTPException(status_code=404, detail="Dataset not found.")
    return datasets[dataset_id]

@app.get("/api/dataset/{dataset_id}/preview")
def get_preview(dataset_id: str):
    if dataset_id not in datasets:
        raise HTTPException(status_code=404, detail="Dataset not found.")
    d = datasets[dataset_id]
    return {
        "headers": d["headers"],
        "rows": d["preview"],
        "count": len(d["preview"])
    }

@app.post("/api/dataset/{dataset_id}/mapping")
def save_mapping(dataset_id: str, mapping: dict):
    if dataset_id not in datasets:
        raise HTTPException(status_code=404, detail="Dataset not found.")
    datasets[dataset_id]["mapping"] = mapping
    return {"message": "Mapping saved", "mapping": mapping}

@app.get("/api/dataset/{dataset_id}/memory")
def memory_audit(dataset_id: str):
    if dataset_id not in datasets:
        raise HTTPException(status_code=404, detail="Dataset not found.")
    d = datasets[dataset_id]
    return {
        "file_size_mb": d["file_size_mb"],
        "peak_rss_mb": d["peak_rss_mb"],
        "heap_used_mb": d["heap_used_mb"],
        "external_mb": d["external_mb"]
    }
