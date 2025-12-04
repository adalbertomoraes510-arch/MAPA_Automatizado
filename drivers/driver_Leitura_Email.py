# ============================================================
# DRIVER: LEITURA E-MAIL — Etapa 1.1
# Versão v2.2 — Recebendo credenciais do painel
# ============================================================

import os
import imaplib
import email
import json
import pandas as pd
import sys
from email.header import decode_header

# ============================================================
# 🆕 RECEBIMENTO DE PARÂMETROS DO EXECUTOR
# ============================================================
PARAM_EMAIL = None
PARAM_SENHA = None

if len(sys.argv) > 1:
    try:
        dados = json.loads(sys.argv[1])
        PARAM_EMAIL = dados.get("email")
        PARAM_SENHA = dados.get("senha")
    except:
        pass

# ============================================================
# DIRETÓRIOS
# ============================================================
ROOT_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
CONFIG_DIR = os.path.join(ROOT_DIR, "config")
LOGS_DIR = os.path.join(ROOT_DIR, "logs")
os.makedirs(LOGS_DIR, exist_ok=True)

FILTRO_PATH = os.path.join(CONFIG_DIR, "filtro_email.json")
CLIENTES_PATH = os.path.join(CONFIG_DIR, "clientes.xlsx")
LOG_PATH = os.path.join(LOGS_DIR, "emails_recebidos.csv")

# ============================================================
# CONFIGURAÇÕES
# ============================================================
def carregar_configuracoes():
    try:
        with open(FILTRO_PATH, "r", encoding="utf-8") as f:
            return json.load(f)
    except:
        return {
            "palavras_chave_assunto": ["MAPA"],
            "extensoes_permitidas": [".xlsx", ".xls"],
            "verificar_remetente": True
        }

def carregar_clientes():
    try:
        df = pd.read_excel(CLIENTES_PATH)
        return df["email"].dropna().str.lower().tolist()
    except:
        return []

# ============================================================
# LEITURA IMAP
# ============================================================
def ler_emails(remetente, senha):

    print("\n=== ETAPA 1.1 — LEITURA DE EMAILS ===")

    filtro = carregar_configuracoes()
    lista_emails_clientes = carregar_clientes()

    mail = imaplib.IMAP4_SSL("imap.gmail.com")
    mail.login(remetente, senha)
    mail.select("inbox")

    result, data = mail.search(None, "ALL")
    ids = data[0].split()

    resultados = []

    for num in ids[-200:]:
        res, dados = mail.fetch(num, "(RFC822)")
        msg = email.message_from_bytes(dados[0][1])

        assunto_raw = decode_header(msg["Subject"])[0]
        assunto = assunto_raw[0]
        if isinstance(assunto, bytes):
            assunto = assunto.decode(assunto_raw[1] or "utf-8", errors="ignore")

        remet = msg.get("From", "")

        possui_anexo = False
        extensao_valida = False

        for part in msg.walk():
            arquivo = part.get_filename()
            if arquivo:
                possui_anexo = True
                if any(arquivo.lower().endswith(ext) for ext in filtro["extensoes_permitidas"]):
                    extensao_valida = True

        assunto_valido = any(k.lower() in assunto.lower() for k in filtro["palavras_chave_assunto"])
        remetente_valido = (not filtro["verificar_remetente"]) or \
                           any(c in remet.lower() for c in lista_emails_clientes)

        if assunto_valido and remetente_valido and extensao_valida:
            resultados.append({
                "Data": msg.get("Date"),
                "Remetente": remet,
                "Assunto": assunto,
                "Possui_Anexo": "Sim" if possui_anexo else "Não"
            })

    mail.logout()

    if resultados:
        pd.DataFrame(resultados).to_csv(LOG_PATH, index=False, encoding="utf-8-sig")
        print(f"\n📩 E-mails válidos encontrados: {len(resultados)}")
        print(f"📄 Log salvo em: {LOG_PATH}")
    else:
        print("\n⚠️ Nenhum e-mail correspondente encontrado.")


# ============================================================
# EXECUÇÃO PRINCIPAL
# ============================================================
def executar():
    remetente = PARAM_EMAIL
    senha = PARAM_SENHA

    if not remetente or not senha:
        print("[ERRO] Email e senha não recebidos do painel.")
        return

    ler_emails(remetente, senha)


if __name__ == "__main__":
    executar()
