from fastapi import FastAPI, HTTPException
from pydantic import BaseModel
from typing import List, Dict, Any, Optional
from pymongo import MongoClient

# Importamos los servicios que vas a programar abajo
import agent_service
import risk_analytics
import report_generator

app = FastAPI(title="Servicio de IA - Segundo Parcial Ingeniería de Software 1")

# ── CONFIGURACIÓN DE MONGODB ATLAS ──────────────────────────────────────────
MONGO_URI = "mongodb+srv://madelinejb17_db_user:1ZcPb01yn1UfHSrI@workflow.k80lalw.mongodb.net/workflow_db?retryWrites=true&w=majority"

try:
    client = MongoClient(MONGO_URI)
    db = client["workflow_db"]  # Instancia global de la base de datos
    print("🚀 Conexión exitosa a MongoDB Atlas desde FastAPI")
except Exception as e:
    print(f"❌ Error al conectar a MongoDB Atlas: {e}")
# ────────────────────────────────────────────────────────────────────────────

# --- MODELOS DE DATOS (Pydantic) ---
class TextRequest(BaseModel):
    text: str

class RiskEvaluationRequest(BaseModel):
    procedure_id: str
    current_node: str
    historical_times: List[float]  # Tiempos en horas tomados de MongoDB

class ReportRequest(BaseModel):
    prompt: str

# --- ENDPOINTS ---

# 1. Agente Inteligente Front-Desk (Atención al cliente y Clasificación)
@app.post("/ai/front-desk")
async def front_desk_agent(request: TextRequest):
    try:
        resultado = agent_service.classificar_solicitud_y_requisitos(request.text)
        return resultado
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

# 2. Motor de Enrutamiento Inteligente y Análisis de Riesgo
@app.post("/ai/predict-risk")
async def predict_workflow_risk(request: RiskEvaluationRequest):
    try:
        analisis = risk_analytics.evaluar_riesgo_y_ruta(
            request.procedure_id, 
            request.current_node, 
            request.historical_times
        )
        return analisis
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

# 3. Generador Dinámico de Reportes por Lenguaje Natural
@app.post("/ai/generate-report")
async def generate_dynamic_report(request: ReportRequest):
    try:
        reporte = report_generator.procesar_prompt_reporte(request.prompt)
        return reporte
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))