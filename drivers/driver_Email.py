# ============================================================
# DRIVER: EMAIL — Envio Automático (Etapa 0 - MAPA)
# Versão: v2.4 — MODELO B (somente clientes pendentes/erro)
# ============================================================

import os
import json
import smtplib
import time
import datetime
import pandas as pd
import sys
from email.message import EmailMessage

# ============================================================
# RECEBIMENTO DE PARÂMETROS DO EXECUTOR
# ============================================================
PARAM_EMAIL = None
PARAM_SENHA = None
LISTA_CLIENTES = []   # necessário para MODELO B

if len(sys.argv) > 1:
    try:
        dados = json.loads(sys.argv[1])
        PARAM_EMAIL = dados.get("email")
        PARAM_SENHA = dados.get("senha")
        LISTA_CLIENTES = dados.get("clientes", [])
    except Exception as e:
        print("[ERRO] Não foi possível interpretar parâmetros enviados pelo executor:", e)

# ============================================================
# DIRETÓRIOS
# ============================================================
ROOT_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
CONFIG_DIR = os.path.join(ROOT_DIR, "config")
LOGS_DIR = os.path.join(ROOT_DIR, "logs")
OUTPUT_DIR = os.path.join(ROOT_DIR, "output")
TEMPLATES_PERSONALIZADOS_DIR = os.path.join(CONFIG_DIR, "templates_personalizados")

os.makedirs(LOGS_DIR, exist_ok=True)

CLIENTES_PATH = os.path.join(CONFIG_DIR, "clientes.xlsx")
TEMPLATE_PADRAO_PATH = os.path.join(CONFIG_DIR, "email_template_padrao.json")
LOG_PATH = os.path.join(LOGS_DIR, "envios_email.csv")

# ============================================================
# LEITURA DE CONFIGURAÇÕES
# ============================================================
def carregar_clientes():
    try:
        df = pd.read_excel(CLIENTES_PATH)
        df = df[df["ativo"] == 1]
        return df.to_dict(orient="records")
    except Exception as e:
        print(f"[ERRO] Falha ao ler planilha de clientes: {e}")
        return []

def carregar_template(cliente_nome):
    try:
        nome_arquivo = f"email_template_personalizado_{cliente_nome}.json"
        caminho = os.path.join(TEMPLATES_PERSONALIZADOS_DIR, nome_arquivo)

        if os.path.exists(caminho):
            with open(caminho, "r", encoding="utf-8") as f:
                return json.load(f)

        # fallback → template padrão
        with open(TEMPLATE_PADRAO_PATH, "r", encoding="utf-8") as f:
            return json.load(f)

    except Exception:
        return {
            "assunto": "Solicitação de informações — Produtos Controlados",
            "corpo": "Prezados, favor encaminhar a planilha referente ao período."
        }

# ============================================================
# ENVIO DE E-MAIL
# ============================================================
def enviar_email(cliente, remetente, senha):
    inicio = time.time()
    status = "SUCESSO"
    erro = ""

    cliente_nome = cliente["nome"]
    cliente_email = cliente["email"]
    arquivo_modelo = str(cliente.get("arquivo_modelo", "")).strip()

    template = carregar_template(cliente_nome)
    hoje = datetime.datetime.now()

    # próximo dia 8 (prazo do MAPA)
    if hoje.day < 8:
        proximo_dia_8 = hoje.replace(day=8)
    else:
        ano = hoje.year + (1 if hoje.month == 12 else 0)
        mes = 1 if hoje.month == 12 else hoje.month + 1
        proximo_dia_8 = datetime.datetime(ano, mes, 8)

    mes_ref = proximo_dia_8 - datetime.timedelta(days=proximo_dia_8.day)
    meses_pt = {
        "January": "Janeiro", "February": "Fevereiro", "March": "Março",
        "April": "Abril", "May": "Maio", "June": "Junho",
        "July": "Julho", "August": "Agosto", "September": "Setembro",
        "October": "Outubro", "November": "Novembro", "December": "Dezembro"
    }
    mes_pt = meses_pt.get(mes_ref.strftime("%B"))

    assunto = template["assunto"].replace("{cliente}", cliente_nome)

    corpo = template["corpo"]
    corpo = corpo.replace("{cliente}", cliente_nome)
    corpo = corpo.replace("{mes_referencia}", mes_pt)
    corpo = corpo.replace("{ano_referencia}", str(mes_ref.year))
    corpo = corpo.replace("{prazo_envio}", proximo_dia_8.strftime("%d/%m/%Y"))

    msg = EmailMessage()
    msg["From"] = remetente
    msg["To"] = cliente_email
    msg["Subject"] = assunto
    msg.set_content(corpo)

    arquivo_anexo = ""
    tamanho_anexo = 0

    # ANEXAR PLANILHA MODELO
    if arquivo_modelo:
        caminho = os.path.join(OUTPUT_DIR, arquivo_modelo)
        if os.path.exists(caminho):
            with open(caminho, "rb") as f:
                data = f.read()
                msg.add_attachment(
                    data,
                    maintype="application",
                    subtype="vnd.openxmlformats-officedocument.spreadsheetml.sheet",
                    filename=os.path.basename(caminho)
                )
            arquivo_anexo = os.path.basename(caminho)
            tamanho_anexo = os.path.getsize(caminho)
        else:
            status = "ERRO"
            erro = f"Arquivo modelo não encontrado: {arquivo_modelo}"

    # ENVIO REAL
    try:
        with smtplib.SMTP("smtp.gmail.com", 587, timeout=60) as smtp:
            smtp.starttls()
            smtp.login(remetente, senha)
            smtp.send_message(msg)
    except Exception as e:
        status = "ERRO"
        erro = str(e)

    duracao = round(time.time() - inicio, 2)

    return {
        "DataHora": datetime.datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
        "Cliente": cliente_nome,
        "Email": cliente_email,
        "Assunto": assunto,
        "Status": status,
        "Erro": erro,
        "ArquivoAnexo": arquivo_anexo,
        "TamanhoAnexo": tamanho_anexo,
        "DuracaoEnvioSeg": duracao
    }

# ============================================================
# LOG
# ============================================================
def registrar_log(linhas):
    import csv
    existe = os.path.exists(LOG_PATH)

    campos = [
        "DataHora", "Cliente", "Email", "Assunto", "Status",
        "Erro", "ArquivoAnexo", "TamanhoAnexo", "DuracaoEnvioSeg"
    ]

    with open(LOG_PATH, "a", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, fieldnames=campos)
        if not existe:
            writer.writeheader()
        for linha in linhas:
            writer.writerow(linha)

# ============================================================
# EXECUÇÃO PRINCIPAL
# ============================================================
def executar_envio():
    print("=== ETAPA 0 — ENVIO (MODELO B) ===")

    remetente = PARAM_EMAIL
    senha = PARAM_SENHA

    if not remetente or not senha:
        print("[ERRO] Painel não enviou e-mail/senha.")
        return

    # NOVO: apenas clientes enviados pelo executor (MODELO B)
    todos = carregar_clientes()
    clientes = [c for c in todos if c["nome"] in LISTA_CLIENTES]

    if not clientes:
        print("Nenhum cliente pendente para processamento.")
        return

    resultados = []

    for c in clientes:
        print(f"Enviando para {c['nome']}...", end="")
        r = enviar_email(c, remetente, senha)
        resultados.append(r)
        print(f" {r['Status']}")
        time.sleep(1)

    registrar_log(resultados)
    print("\nLogs salvos em:", LOG_PATH)


if __name__ == "__main__":
    executar_envio()
