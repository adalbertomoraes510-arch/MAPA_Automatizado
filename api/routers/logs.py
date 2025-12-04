# ============================================================
# ROTA: LOGS — Consulta de logs gerados nas etapas
# (VERSÃO FINAL + ÚLTIMOS 4 MESES + ALTA PERFORMANCE)
# ============================================================

from fastapi import APIRouter
import pandas as pd
import os
from datetime import datetime
from dateutil.relativedelta import relativedelta
from io import StringIO

router = APIRouter(prefix="/logs", tags=["Logs"])

BASE_DIR = os.path.dirname(os.path.dirname(os.path.dirname(__file__)))
LOGS_DIR = os.path.join(BASE_DIR, "logs")
CONFIG_DIR = os.path.join(BASE_DIR, "config")

LOG_EMAILS = os.path.join(LOGS_DIR, "envios_email.csv")
CLIENTES_FILE = os.path.join(CONFIG_DIR, "clientes.xlsx")


# ============================================================
# FORMATAR MÊS
# ============================================================
def formatar_mes(iso_mes):
    if not isinstance(iso_mes, str) or "-" not in iso_mes:
        return iso_mes

    ano, mes = iso_mes.split("-")
    nomes = {
        "01": "jan", "02": "fev", "03": "mar", "04": "abr",
        "05": "mai", "06": "jun", "07": "jul", "08": "ago",
        "09": "set", "10": "out", "11": "nov", "12": "dez",
    }
    return f"{nomes.get(mes, mes)}/{ano}"


# ============================================================
# ASSUNTO → ETAPA
# ============================================================
def identificar_etapa(assunto):

    if not isinstance(assunto, str):
        return "?"

    t = assunto.lower()

    if "solicita" in t and "inform" in t:
        return "1.0"
    if "leitura" in t:
        return "1.1"
    if "baixar" in t or "download" in t:
        return "1.2"
    if "valida" in t:
        return "2.0"
    if "siproquim" in t:
        return "3.0"
    if "mapa consolidado" in t or "geração do mapa" in t:
        return "4.0"
    if "envio" in t and "cliente" in t:
        return "5.0"

    return "?"


# ============================================================
# MAPA → CAMPOS DO FRONTEND
# ============================================================
ETAPAS_MAP = {
    "1.0": "E1_0",
    "1.1": "E1_1",
    "1.2": "E1_2",
    "2.0": "E2_0",
    "3.0": "E3_0",
    "4.0": "E4_0",
    "5.0": "E5_0",
}


# ============================================================
# ÚLTIMOS 4 MESES (mês atual + 3 anteriores)
# ============================================================
def meses_validos():
    lista = []
    atual = datetime.now().replace(day=1)

    for i in range(4):  # atual + 3 anteriores
        m = (atual - relativedelta(months=i)).strftime("%Y-%m")
        lista.append(m)

    return lista


# ============================================================
# ROTA PRINCIPAL — CONSOLIDADO
# ============================================================
@router.get("/consolidado")
def logs_consolidados():

    meses_permitidos = meses_validos()

    # 1) Carregar clientes
    df_cli = pd.read_excel(CLIENTES_FILE)
    df_cli["nome"] = df_cli["nome"].astype(str)

    if "ativo" not in df_cli.columns:
        df_cli["ativo"] = 1

    if "usa_siproquim" not in df_cli.columns:
        df_cli["usa_siproquim"] = 0

    # 2) Carregar logs (somente 1000 últimas linhas)
    if os.path.exists(LOG_EMAILS):
        with open(LOG_EMAILS, "rb") as f:
            f.seek(0, os.SEEK_END)
            size = f.tell()
            block = 50000  # bytes aproximados para últimas ~1000 linhas
            data = b""

            while len(data.splitlines()) < 1100 and size > 0:
                read_size = min(block, size)
                f.seek(size - read_size)
                data = f.read(read_size) + data
                size -= read_size

        df = pd.read_csv(StringIO(data.decode(errors="ignore")))
    else:
        df = pd.DataFrame(columns=["Cliente", "DataHora", "Assunto", "Status"])

    # Blindagens
    if df.empty:
        df["Cliente"] = ""
        df["DataHora"] = ""
        df["Assunto"] = ""

    df["Cliente"] = df["Cliente"].astype(str)
    df["Assunto"] = df["Assunto"].fillna("").astype(str)
    df["Etapa"] = df["Assunto"].apply(identificar_etapa)

    df["DataHora"] = pd.to_datetime(df["DataHora"], errors="coerce")
    df = df.dropna(subset=["DataHora"])

    df["MesISO"] = df["DataHora"].dt.strftime("%Y-%m")

    # 3) Filtrar apenas meses permitidos
    df = df[df["MesISO"].isin(meses_permitidos)]

    # 4) Pegar último log por cliente/mês
    df_last = (
        df.sort_values("DataHora")
          .groupby(["MesISO", "Cliente"], as_index=False)
          .last()
    )

    registros = []

    # 5) Criar tabela completa para todos os clientes nos últimos 4 meses
    for mes_iso in meses_permitidos:

        for _, cli in df_cli.iterrows():

            cliente = cli["nome"]
            ativo = int(cli["ativo"])
            usa_sipro = int(cli["usa_siproquim"])

            registro = {
                "Cliente": cliente,
                "Mes": formatar_mes(mes_iso),
                "ArquivoAnexo": "",
                "DataExecucao": "",
            }

            # Inicializar etapas
            for etapa, campo in ETAPAS_MAP.items():

                if ativo == 0:
                    registro[campo] = "Inativo"
                elif etapa == "3.0" and usa_sipro == 0:
                    registro[campo] = "N/D"
                else:
                    registro[campo] = "Pendente"

            # Verificar se há log real
            linha = df_last[(df_last["MesISO"] == mes_iso) & (df_last["Cliente"] == cliente)]

            if not linha.empty:

                linha = linha.iloc[0]
                etapa_real = linha["Etapa"]

                if etapa_real in ETAPAS_MAP:
                    campo = ETAPAS_MAP[etapa_real]
                    registro[campo] = "Concluído" if linha["Status"] == "SUCESSO" else "Erro"

                registro["DataExecucao"] = str(linha["DataHora"])
                registro["ArquivoAnexo"] = linha.get("ArquivoAnexo", "")

            registros.append(registro)

    return registros
