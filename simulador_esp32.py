import time
import random
import requests

URL_SERVIDOR = "http://127.0.0"

print("Iniciando simulação de bancada... Pressione Ctrl+C para parar.")

while True:
    cenario = random.choices(["normal", "alerta", "critico"], weights=[0.7, 0.2, 0.1])[0]

    if cenario == "normal":
        dados = {
            "temperatura": round(random.uniform(25.0, 39.0), 1),
            "corrente": round(random.uniform(0.5, 1.9), 2),
            "vibracao": round(random.uniform(0.05, 0.24), 3)
        }
    elif cenario == "alerta":
        dados = {
            "temperatura": round(random.uniform(40.5, 54.0), 1),
            "corrente": round(random.uniform(2.1, 3.9), 2),
            "vibracao": round(random.uniform(0.26, 0.54), 3)
        }
    else:
        dados = {
            "temperatura": round(random.uniform(55.5, 70.0), 1),
            "corrente": round(random.uniform(4.1, 6.5), 2),
            "vibracao": round(random.uniform(0.56, 1.10), 3)
        }

    try:
        resposta = requests.post(URL_SERVIDOR, json=dados)
        print(f"Enviado: {dados} -> Risco: {resposta.json()['nivel_risco']}")
    except Exception as e:
        print("Aguardando servidor.py iniciar...", e)

    time.sleep(2)
