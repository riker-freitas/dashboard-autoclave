import sqlite3
from datetime import datetime
import dashboard
from fastapi import FastAPI
from pydantic import BaseModel
import uvicorn

app = FastAPI(title="API Monitoramento Autoclave")
DB_NAME = "autoclave_dados.db"

class LeituraSensores(BaseModel):
    temperatura: float
    corrente: float
    vibracao: float

def inicializar_banco():
    conn = sqlite3.connect(DB_NAME)
    cursor = conn.cursor()
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS leituras (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            timestamp TEXT NOT NULL,
            temperatura REAL NOT NULL,
            corrente REAL NOT NULL,
            vibracao REAL NOT NULL,
            nivel_risco TEXT NOT NULL,
            diagnostico TEXT NOT NULL
        )
    """)
    conn.commit()
    conn.close()

def classificar_risco(temp: float, corr: float, vib: float):
    # Critérios Críticos (Nível Vermelho - Escala de Bancada)
    if temp > 55.0 or corr > 4.0 or vib > 0.55:
        motivos = []
        if temp > 55.0: motivos.append("Superaquecimento crítico")
        if corr > 4.0: motivos.append("Sobrecorrente severa")
        if vib > 0.55: motivos.append("Vibração mecânica crítica")
        return "VERMELHO", " | ".join(motivos)

    # Critérios de Alerta / Degradação (Nível Amarelo - Escala de Bancada)
    if temp > 40.0 or corr > 2.0 or vib > 0.25:
        motivos = []
        if temp > 40.0: motivos.append("Temperatura acima do nominal")
        if corr > 2.0: motivos.append("Elevação de corrente na carga")
        if vib > 0.25: motivos.append("Desgaste/vibração moderada")
        return "AMARELO", " | ".join(motivos)

    # Operação Normal (Nível Verde)
    return "VERDE", "Operação dentro dos parâmetros normais"


