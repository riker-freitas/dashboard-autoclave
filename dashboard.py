import sqlite3
import time
import numpy as np
import pandas as pd
import plotly.express as px
import streamlit as st
from datetime import datetime

st.set_page_config(
    page_title="Monitoramento Preditivo - Autoclave Hospitalar",
    layout="wide"
)

DB_NAME = "autoclave_dados.db"

def garantir_banco():
    conn = sqlite3.connect(DB_NAME)
    conn.execute("""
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

def classificar_risco(temp, corr, vib):
    if temp > 55.0 or corr > 4.0 or vib > 0.55:
        return "VERMELHO", "Condição crítica / intervenção imediata"
    if temp > 40.0 or corr > 2.0 or vib > 0.25:
        return "AMARELO", "Indícios de degradação / inspeção recomendada"
    return "VERDE", "Operação dentro dos parâmetros normais"

def gerar_leitura_bancada(modo="automatico"):
    if modo == "automatico":
        modo = np.random.choice(["normal", "alerta", "critico"], p=[0.7, 0.2, 0.1])

    if modo == "normal":
        temp = round(np.random.uniform(25.0, 39.0), 1)
        corr = round(np.random.uniform(0.5, 1.9), 2)
        vib = round(np.random.uniform(0.05, 0.24), 3)
    elif modo == "alerta":
        temp = round(np.random.uniform(40.5, 54.0), 1)
        corr = round(np.random.uniform(2.1, 3.9), 2)
        vib = round(np.random.uniform(0.26, 0.54), 3)
    else:
        temp = round(np.random.uniform(55.5, 70.0), 1)
        corr = round(np.random.uniform(4.1, 6.5), 2)
        vib = round(np.random.uniform(0.56, 1.10), 3)

    risco, diag = classificar_risco(temp, corr, vib)
    agora = datetime.now().strftime("%H:%M:%S")

    garantir_banco()
    conn = sqlite3.connect(DB_NAME)
    conn.execute("""
        INSERT INTO leituras (timestamp, temperatura, corrente, vibracao, nivel_risco, diagnostico)
        VALUES (?, ?, ?, ?, ?, ?)
    """, (agora, temp, corr, vib, risco, diag))
    conn.commit()
    conn.close()

def carregar_dados(limite=50):
    garantir_banco()
    conn = sqlite3.connect(DB_NAME)
    df = pd.read_sql_query(f"SELECT * FROM leituras ORDER BY id DESC LIMIT {limite}", conn)
    conn.close()
    return df.iloc[::-1]

st.title("Monitoramento Inteligente e Manutenção Preditiva — Autoclave Hospitalar")

with st.sidebar:
    st.header("Simulador de Bancada")
    simulacao_auto = st.checkbox("Rodar Simulação Automática (2s)", value=False)
    
    st.divider()
    st.subheader("Testes Manuais")
    if st.button("Simular Normal (Verde)"):
        gerar_leitura_bancada("normal")
    if st.button("Simular Alerta (Amarelo)"):
        gerar_leitura_bancada("alerta")
    if st.button("Simular Crítico (Vermelho)"):
        gerar_leitura_bancada("critico")

if simulacao_auto:
    gerar_leitura_bancada("automatico")

df = carregar_dados(limite=50)

if df.empty:
    st.info("Marque 'Rodar Simulação Automática (2s)' ou clique nos botões à esquerda para iniciar.")
else:
    ultima = df.iloc[-1]
    risco_atual = ultima["nivel_risco"]

    if risco_atual == "VERDE":
        st.success(f"STATUS OPERACIONAL: NÍVEL VERDE — {ultima['diagnostico']}")
    elif risco_atual == "AMARELO":
        st.warning(f"STATUS OPERACIONAL: NÍVEL AMARELO — {ultima['diagnostico']}")
    else:
        st.error(f"STATUS OPERACIONAL: NÍVEL VERMELHO — {ultima['diagnostico']}")

    col1, col2, col3 = st.columns(3)
    col1.metric("Temperatura (DS18B20)", f"{ultima['temperatura']:.1f} °C")
    col2.metric("Corrente Elétrica (SCT-013)", f"{ultima['corrente']:.2f} A")
    col3.metric("Vibração RMS (MPU6050)", f"{ultima['vibracao']:.3f} g")

    g1, g2, g3 = st.columns(3)
    with g1:
        st.plotly_chart(px.line(df, x="timestamp", y="temperatura", title="Temperatura (°C)"), use_container_width=True)
    with g2:
        st.plotly_chart(px.line(df, x="timestamp", y="corrente", title="Corrente (A)"), use_container_width=True)
    with g3:
        st.plotly_chart(px.line(df, x="timestamp", y="vibracao", title="Vibração (g)"), use_container_width=True)

    with st.expander("Histórico Salvo no Banco SQLite3"):
        st.dataframe(df.iloc[::-1], use_container_width=True)

if simulacao_auto:
    time.sleep(2)
    st.rerun()
