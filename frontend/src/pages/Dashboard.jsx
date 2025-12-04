// ============================================================
// DASHBOARD — Painel MAPA Automatizado
// Versão com travas antidualidade + tratamento profissional
// ============================================================

import React, { useEffect, useState } from "react";
import axios from "axios";
import EtapaCard from "../components/EtapaCard";
import { AgGridReact } from "ag-grid-react";

import "ag-grid-community/styles/ag-grid.css";
import "ag-grid-community/styles/ag-theme-balham.css";

const API_BASE = "http://127.0.0.1:8000";

export default function Dashboard() {
  const [dados, setDados] = useState([]);
  const [loading, setLoading] = useState(false);

  const [modalAberto, setModalAberto] = useState(false);
  const [email, setEmail] = useState("");
  const [senha, setSenha] = useState("");
  const [etapaSelecionada, setEtapaSelecionada] = useState(null);
  const [processando, setProcessando] = useState(false);

  const [estadoEtapas, setEstadoEtapas] = useState({
    0: null,
    1: null,
    2: null,
    3: null,
    4: null,
    5: null,
    6: null,
  });

  // ============================================================
  // ETAPAS DOS CARDS
  // ============================================================
  const etapas = [
    { id: 0, titulo: "Envio de E-mail", cor: "bg-red-600", icone: "📤" },
    { id: 1, titulo: "Leitura de E-mails", cor: "bg-green-600", icone: "✉️" },
    { id: 2, titulo: "Baixar Planilhas", cor: "bg-yellow-500", icone: "📥" },
    { id: 3, titulo: "Validação de Dados", cor: "bg-blue-500", icone: "📋" },
    { id: 4, titulo: "SIPROQUIM", cor: "bg-purple-600", icone: "🧪" },
    { id: 5, titulo: "Geração do MAPA", cor: "bg-indigo-500", icone: "📊" },
    { id: 6, titulo: "Envio ao Cliente", cor: "bg-cyan-700", icone: "📨" },
  ];

  // ============================================================
  // STATUS DA TABELA
  // ============================================================
  const traduzirStatus = (v) => {
    if (v === "Concluído") return { status: "ok" };
    if (v === "Erro") return { status: "erro" };
    return null;
  };

  // ============================================================
  // CARREGAR LOGS
  // ============================================================
  const carregarDados = async () => {
    try {
      const resp = await axios.get(`${API_BASE}/logs/consolidado`);
      const registros = Array.isArray(resp.data) ? resp.data : [];
      setDados(registros);

      if (registros.length > 0) {
        const ultimo = registros[0];
        setEstadoEtapas({
          0: traduzirStatus(ultimo.E1_0),
          1: traduzirStatus(ultimo.E1_1),
          2: traduzirStatus(ultimo.E1_2),
          3: traduzirStatus(ultimo.E2_0),
          4: traduzirStatus(ultimo.E3_0),
          5: traduzirStatus(ultimo.E4_0),
          6: traduzirStatus(ultimo.E5_0),
        });
      }
    } catch {}
  };

  useEffect(() => {
    carregarDados();
  }, []);

  // ============================================================
  // EXECUTAR ETAPA
  // ============================================================
  const executarEtapa = async () => {
    setProcessando(true);

    try {
      const resp = await axios.post(
        `${API_BASE}/executar/etapa/${etapaSelecionada}`,
        { email, senha }
      );

      const st = resp.data.status;
      const msg = resp.data.mensagem;

      // 🔥 AJUSTE — Mensagem bonita + emojis
      if (st === "nenhum_envio") {
        alert(`📭 Nenhum envio realizado\n\n${msg}`);
        setModalAberto(false);
        setSenha("");
        setProcessando(false);
        return;
      }

      alert(`📨 Resultado da Etapa ${etapaSelecionada}\n\n${msg}`);
      carregarDados();

    } catch {
      alert("❌ Erro ao executar etapa.");
    }

    setProcessando(false);
    setModalAberto(false);
    setSenha("");
  };

  // ============================================================
  // CÉLULAS DA TABELA
  // ============================================================
  const statusCell = (params) => {
    const value = params.value;

    if (value === "Concluído") {
      return (
        <span className="px-2 py-1 rounded-md bg-green-100 text-green-700 font-bold flex items-center gap-1">
          ✔ Sucesso
        </span>
      );
    }

    const map = {
      "Erro": "bg-red-100 text-red-700",
      "Pendente": "bg-yellow-100 text-yellow-700",
      "N/A": "bg-gray-200 text-gray-600", // 🔥 Corrigido
    };

    return (
      <span className={`px-2 py-1 rounded-md ${map[value] || ""}`}>
        {value}
      </span>
    );
  };

  // ============================================================
  // COLUNAS
  // ============================================================
  const colunas = [
    { headerName: "Mês", field: "Mes", width: 110 },
    { headerName: "Cliente", field: "Cliente", flex: 1 },

    { headerName: "1.0 Envio", field: "E1_0", width: 130, cellRenderer: statusCell },
    { headerName: "1.1 Leitura", field: "E1_1", width: 130, cellRenderer: statusCell },
    { headerName: "1.2 Download", field: "E1_2", width: 130, cellRenderer: statusCell },
    { headerName: "2.0 Validação", field: "E2_0", width: 140, cellRenderer: statusCell },
    { headerName: "3.0 Siproquim", field: "E3_0", width: 140, cellRenderer: statusCell },
    { headerName: "4.0 MAPA", field: "E4_0", width: 130, cellRenderer: statusCell },
    { headerName: "5.0 Cliente", field: "E5_0", width: 130, cellRenderer: statusCell },

    { headerName: "Arquivo", field: "ArquivoAnexo", flex: 1 },
    { headerName: "Execução", field: "DataExecucao", width: 180 },
  ];

  // ============================================================
  // RENDER
  // ============================================================
  return (
    <div className="p-6 bg-gray-50 min-h-screen">

      <h1 className="text-3xl font-extrabold text-gray-800 mb-6">
        Painel Operacional — MAPA Automatizado
      </h1>

      {/* CARDS */}
      <div className="grid grid-cols-1 sm:grid-cols-2 md:grid-cols-3 lg:grid-cols-7 gap-4 mb-8">
        {etapas.map((etapa) => (
          <EtapaCard
            key={etapa.id}
            etapa={etapa}
            resultado={estadoEtapas[etapa.id]}
            aoExecutar={() => {
              if (processando) return;
              setEtapaSelecionada(etapa.id);
              setModalAberto(true);
            }}
          />
        ))}
      </div>

      {/* TABELA */}
      <div className="ag-theme-balham" style={{ width: "100%", height: "560px" }}>
        <AgGridReact
          rowData={dados}
          columnDefs={colunas}
          pagination={true}
          paginationPageSize={12}
          paginationPageSizeSelector={false}
          animateRows={true}
        />
      </div>

      {/* MODAL */}
      {modalAberto && (
        <div className="fixed inset-0 bg-black/50 flex items-center justify-center z-50">
          <div className="bg-white p-6 rounded-xl shadow-xl w-96">

            <h2 className="text-xl font-bold mb-4">
              Executar etapa {etapaSelecionada}
            </h2>

            {/* 🔥 AJUSTE — Legenda com emojis profissionais */}
            <div className="mb-4 text-sm text-gray-700 bg-gray-100 p-3 rounded-lg">
              <p className="mb-1">🟢 <strong>Etapa concluída</strong> — execução realizada com sucesso</p>
              <p className="mb-1">🟡 <strong>Etapa bloqueada</strong> — execução impedida por regra do sistema</p>
              <p>🔴 <strong>Erro</strong> — falha na execução da etapa</p>
            </div>

            <label className="block mb-2 font-semibold">E-mail:</label>
            <input
              type="text"
              className="w-full border rounded px-3 py-2 mb-4"
              value={email}
              onChange={(e) => setEmail(e.target.value)}
              disabled={processando}
            />

            <label className="block mb-2 font-semibold">Senha de App:</label>
            <input
              type="password"
              className="w-full border rounded px-3 py-2 mb-4"
              value={senha}
              onChange={(e) => setSenha(e.target.value)}
              disabled={processando}
            />

            <button
              onClick={executarEtapa}
              disabled={processando}
              className={`w-full text-white py-2 rounded-lg font-bold ${
                processando ? "bg-gray-400" : "bg-blue-600 hover:bg-blue-700"
              }`}
            >
              {processando ? "Processando..." : "Executar"}
            </button>

            <button
              onClick={() => !processando && setModalAberto(false)}
              className="w-full mt-3 bg-gray-300 hover:bg-gray-400 text-black py-2 rounded-lg font-semibold"
              disabled={processando}
            >
              Cancelar
            </button>

          </div>
        </div>
      )}
    </div>
  );
}
