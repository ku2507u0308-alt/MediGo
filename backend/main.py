from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles
from fastapi.responses import FileResponse
from pydantic import BaseModel
import pandas as pd
import os

# ---------------------------
# APP INIT
# ---------------------------
app = FastAPI(title="MediGo AI Backend")

# ---------------------------
# CORS (ALLOW FRONTEND)
# ---------------------------
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],   # allow all for now
    allow_methods=["*"],
    allow_headers=["*"],
)

# ---------------------------
# LOAD DATASET
# ---------------------------
DATASET_PATH = "drugs.csv"

if os.path.exists(DATASET_PATH):
    df = pd.read_csv(DATASET_PATH)
    df.columns = df.columns.str.strip().str.lower()
    print("✅ drugs.csv loaded")
else:
    df = pd.DataFrame(columns=["symptom", "medicine"])
    print("❌ drugs.csv not found")

# ---------------------------
# REQUEST MODEL
# ---------------------------
class PrescriptionReq(BaseModel):
    symptoms: str
    medicine: str
    patient_age: int

# ---------------------------
# API ROUTE (AI VALIDATION)
# ---------------------------
@app.post("/api/ai-validate")
async def ai_validate(req: PrescriptionReq):

    if df.empty:
        return {
            "valid": False,
            "safety_score": 0,
            "message": "Dataset not loaded",
            "reason": "drugs.csv missing or empty"
        }

    # 🔥 CLEAN DATA (CRITICAL FIX)
    clean_df = df.copy()
    clean_df["symptom"] = clean_df["symptom"].astype(str).str.lower().str.strip()
    clean_df["medicine"] = clean_df["medicine"].astype(str).str.lower().str.strip()

    symptom = req.symptoms.lower().strip()
    medicine = req.medicine.lower().strip()

    match = clean_df[
        (clean_df["symptom"] == symptom) &
        (clean_df["medicine"] == medicine)
    ]

    if not match.empty:
        return {
            "valid": True,
            "safety_score": 100,
            "message": "AI validated prescription successfully"
        }

    return {
        "valid": False,
        "safety_score": 40,
        "message": "AI WARNING",
        "reason": "Medicine does not match symptom in dataset"
    }

# ---------------------------
# SERVE FRONTEND
# ---------------------------
@app.get("/")
def serve_frontend():
    return FileResponse("static/index.html")

app.mount("/static", StaticFiles(directory="static"), name="static")