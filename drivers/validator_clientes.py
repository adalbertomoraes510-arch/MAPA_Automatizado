# ============================================================
# DRIVER: Validador da Planilha de Clientes — MODO RÍGIDO
# ============================================================

import os
import pandas as pd

ROOT_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
CONFIG_DIR = os.path.join(ROOT_DIR, "config")
OUTPUT_DIR = os.path.join(ROOT_DIR, "output")
LOGS_DIR = os.path.join(ROOT_DIR, "logs")

CLIENTES_PATH = os.path.join(CONFIG_DIR, "clientes.xlsx")
VALIDACAO_LOG_PATH = os.path.join(LOGS_DIR, "validacao_clientes.csv")

os.makedirs(LOGS_DIR, exist_ok=True)

def validar_clientes():

    erros = []

    # 1) Ler planilha
    try:
        df = pd.read_excel(CLIENTES_PATH)
    except Exception as e:
        return False, [f"Falha ao ler clientes.xlsx: {e}"]

    # 2) Colunas obrigatórias
    obrigatorias = ["nome", "email", "ativo", "arquivo_modelo", "usa_siproquim"]

    for col in obrigatorias:
        if col not in df.columns:
            erros.append(f"Coluna obrigatória ausente: {col}")

    if erros:
        return False, erros

    # 3) Validar linha por linha
    for idx, row in df.iterrows():
        nome = str(row["nome"]).strip()
        email = str(row["email"]).strip()
        ativo = row["ativo"]
        arquivo_modelo = str(row["arquivo_modelo"]).strip()
        usa_sipro = row["usa_siproquim"]

        if not nome:
            erros.append(f"Linha {idx+2}: nome vazio")

        if not email or "@" not in email:
            erros.append(f"Linha {idx+2}: email inválido ({email})")

        if ativo not in [0, 1]:
            erros.append(f"Linha {idx+2}: ativo deve ser 0 ou 1")

        if ativo == 1:
            caminho = os.path.join(OUTPUT_DIR, arquivo_modelo)
            if not os.path.exists(caminho):
                erros.append(f"Linha {idx+2}: arquivo_modelo '{arquivo_modelo}' não encontrado")

        if usa_sipro not in [0, 1]:
            erros.append(f"Linha {idx+2}: usa_siproquim deve ser 0 ou 1")

    # 4) Retornar resultado
    if erros:
        pd.DataFrame({"Erro": erros}).to_csv(VALIDACAO_LOG_PATH, index=False, encoding="utf-8-sig")
        return False, erros

    return True, []
