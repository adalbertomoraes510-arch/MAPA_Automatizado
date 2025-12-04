# ============================================================
# ROTA: ETAPAS — Execução das etapas (PADRONIZADA v1 FINAL)
# ============================================================

from fastapi import APIRouter
from pydantic import BaseModel
from datetime import datetime

from api.utils.executor import executar_etapa

router = APIRouter(prefix="/executar", tags=["Etapas"])


# ============================================================
# MODELO DE ENTRADA
# ============================================================
class Credenciais(BaseModel):
    email: str
    senha: str


# ============================================================
# FUNÇÃO PADRÃO DE RESPOSTA DA API (VERSÃO FINAL)
# — Todas as etapas SEMPRE retornam este formato —
# ============================================================
def resposta_padrao(
    numero_etapa: int,
    status_execucao: str,
    mensagem_usuario: str,
    mensagem_tecnica: str = "",
    logs=None,
    bloqueado: bool = False,
):
    """
    Estrutura padronizada de resposta para todas as etapas.
    """

    if logs is None:
        logs = []

    return {
        "etapa": numero_etapa,
        "status_execucao": status_execucao,    # "sucesso" | "erro" | "bloqueado"
        "mensagem_usuario": mensagem_usuario,  # mensagem amigável para interface
        "mensagem_tecnica": mensagem_tecnica,  # detalhes ou stdout do driver
        "logs": logs,                          # logs estruturados (futuro)
        "bloqueado": bloqueado,                # True se a própria regra impediu
        "timestamp": datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    }


# ============================================================
# ROTA PRINCIPAL DE EXECUÇÃO
# ============================================================
@router.post("/etapa/{numero}")
def executar(numero: int, cred: Credenciais):
    """
    Orquestração da execução de qualquer etapa.
    O executor devolve dados sem padronização —
    e aqui convertidos para o formato oficial.
    """

    try:
        resultado = executar_etapa(numero, cred.email, cred.senha)

        # Garantia: o executor SEMPRE deve retornar dicionário
        if not isinstance(resultado, dict):
            return resposta_padrao(
                numero,
                status_execucao="erro",
                mensagem_usuario="O executor retornou um formato inválido.",
                mensagem_tecnica=str(resultado),
                logs=[],
                bloqueado=False,
            )

        # Extração dos campos crus do executor
        status = resultado.get("status", "erro")
        msg = resultado.get("mensagem", "")
        logs = resultado.get("logs", [])

        # -----------------------------
        # BLOQUEIO (nenhum envio, duplicidade etc.)
        # -----------------------------
        if status == "nenhum_envio":
            return resposta_padrao(
                numero,
                status_execucao="bloqueado",
                mensagem_usuario="A etapa foi bloqueada automaticamente.",
                mensagem_tecnica=msg,
                logs=logs,
                bloqueado=True,
            )

        # -----------------------------
        # ERRO REAL
        # -----------------------------
        if status == "erro":
            return resposta_padrao(
                numero,
                status_execucao="erro",
                mensagem_usuario="Ocorreu uma falha ao executar esta etapa.",
                mensagem_tecnica=msg,
                logs=logs,
                bloqueado=False,
            )

        # -----------------------------
        # SUCESSO
        # -----------------------------
        return resposta_padrao(
            numero,
            status_execucao="sucesso",
            mensagem_usuario="Etapa executada com sucesso.",
            mensagem_tecnica=msg,
            logs=logs,
            bloqueado=False,
        )

    except Exception as e:
        # Falhas inesperadas — nunca quebram a API
        return resposta_padrao(
            numero,
            status_execucao="erro",
            mensagem_usuario="Falha inesperada ao executar a etapa.",
            mensagem_tecnica=str(e),
            logs=[],
            bloqueado=False,
        )
