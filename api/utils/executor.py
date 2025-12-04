# ============================================================
# UTILITÁRIO: EXECUTOR DE ETAPAS (modo RÍGIDO + Modelo B + trava duplicidade)
# ============================================================

import os
import subprocess
import json
import pandas as pd

ROOT_DIR = os.path.dirname(os.path.dirname(os.path.dirname(__file__)))
VALIDADOR_PATH = os.path.join(ROOT_DIR, "drivers", "validator_clientes.py")

CLIENTES_XLSX = os.path.join(ROOT_DIR, "config", "clientes.xlsx")
LOG_ENVIO = os.path.join(ROOT_DIR, "logs", "envios_email.csv")


# ============================================================
# VALIDAR PLANILHA
# ============================================================
def validar_planilha_clientes():
    resultado = subprocess.run(
        ["python", VALIDADOR_PATH],
        capture_output=True,
        text=True
    )

    if resultado.returncode != 0:
        return False, resultado.stdout + resultado.stderr

    if "ERRO" in resultado.stdout.upper():
        return False, resultado.stdout

    return True, ""


# ============================================================
# VERIFICA SE JÁ EXISTE ENVIO NESTE MÊS
# ============================================================
def envio_ja_realizado_mes_atual():
    if not os.path.exists(LOG_ENVIO):
        return False, None

    df = pd.read_csv(LOG_ENVIO, encoding="utf-8")
    if df.empty:
        return False, None

    df["DataHora"] = pd.to_datetime(df["DataHora"], errors="coerce")
    hoje = pd.Timestamp.now()

    registros_mes = df[
        (df["DataHora"].dt.month == hoje.month) &
        (df["DataHora"].dt.year == hoje.year)
    ]

    if registros_mes.empty:
        return False, None

    return True, registros_mes


# ============================================================
# IDENTIFICA CLIENTES PENDENTES PARA O MÊS (MODELO B)
# ============================================================
def clientes_pendentes_mes():
    # ler planilha total
    df_cli = pd.read_excel(CLIENTES_XLSX)
    df_cli = df_cli[df_cli["ativo"] == 1]

    nomes_todos = set(df_cli["nome"].astype(str).tolist())

    if not os.path.exists(LOG_ENVIO):
        return list(nomes_todos)

    df_log = pd.read_csv(LOG_ENVIO)
    if df_log.empty:
        return list(nomes_todos)

    df_log["DataHora"] = pd.to_datetime(df_log["DataHora"], errors="coerce")

    hoje = pd.Timestamp.now()
    log_mes = df_log[
        (df_log["DataHora"].dt.month == hoje.month) &
        (df_log["DataHora"].dt.year == hoje.year)
    ]

    # clientes já concluídos neste mês
    concluidos = set(
        log_mes[log_mes["Status"] == "SUCESSO"]["Cliente"].astype(str).tolist()
    )

    # retorna somente os pendentes
    return list(nomes_todos - concluidos)


# ============================================================
# EXECUTAR ETAPA
# ============================================================
def executar_etapa(numero: int, email: str, senha: str):

    # --------------------------------------------------------
    # BLOQUEIO total se já executou esse mês inteiro
    # --------------------------------------------------------
    if numero == 0:
        enviado, _ = envio_ja_realizado_mes_atual()

        # Se já tem envio este mês → bloquear
        if enviado:
            return {
                "status": "nenhum_envio",
                "mensagem": (
                    "📬 Nenhum e-mail foi enviado.\n"
                    "Todos os clientes já estavam concluídos para este mês.\n\n"
                    "A etapa foi bloqueada para evitar **envios duplicados automaticamente**."
                )
            }

        # ----------------------------------------------------
        # VALIDAR PLANILHA
        # ----------------------------------------------------
        ok, msg = validar_planilha_clientes()
        if not ok:
            return {
                "status": "erro",
                "mensagem": "❌ VALIDAÇÃO FALHOU — Processo cancelado.\n\n" + str(msg)
            }

        # ----------------------------------------------------
        # IDENTIFICAR CLIENTES PENDENTES
        # ----------------------------------------------------
        pendentes = clientes_pendentes_mes()

        if not pendentes:
            return {
                "status": "nenhum_envio",
                "mensagem": (
                    "📭 Nenhum cliente precisa de envio.\n"
                    "Todos já foram processados com sucesso neste mês."
                )
            }

    # --------------------------------------------------------
    # SELEÇÃO DO DRIVER
    # --------------------------------------------------------
    try:
        if numero == 0:
            caminho = os.path.join(ROOT_DIR, "drivers", "driver_Email.py")
            payload = json.dumps({
                "email": email,
                "senha": senha,
                "clientes": pendentes  # << AQUI ESTÁ O AJUSTE CRÍTICO
            })

        elif numero == 1:
            caminho = os.path.join(ROOT_DIR, "drivers", "driver_Leitura_Email.py")
            payload = json.dumps({"email": email, "senha": senha})

        else:
            return {"status": "erro", "mensagem": f"Etapa {numero} ainda não implementada."}

        resultado = subprocess.run(
            ["python", caminho, payload],
            capture_output=True,
            text=True
        )

        return {
            "status": "ok" if resultado.returncode == 0 else "erro",
            "mensagem": (resultado.stdout or "") + (resultado.stderr or "")
        }

    except Exception as e:
        return {"status": "erro", "mensagem": str(e)}
