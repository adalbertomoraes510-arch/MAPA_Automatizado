# ============================================================
# API BACKEND — MAPA Automatizado
# Versão: v1.2 (com rota consolidada)
# ============================================================

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

# Importação das rotas
from api.routers import etapas, logs   # logs contém /emails e /consolidado

# ============================================================
# Inicialização da Aplicação
# ============================================================
app = FastAPI(
    title="MAPA_Automatizado API",
    version="1.2",
    description="API das etapas e logs do processo MAPA Automatizado",
)

# ============================================================
# CORS — libera acesso do frontend
# ============================================================
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # alterar em produção
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# ============================================================
# Registro das rotas da API
# ============================================================
app.include_router(etapas.router)   # Rotas das etapas
app.include_router(logs.router)     # /logs/emails e /logs/consolidado

# ============================================================
# Rota raiz
# ============================================================
@app.get("/")
def root():
    return {"status": "API rodando com sucesso 🚀"}
