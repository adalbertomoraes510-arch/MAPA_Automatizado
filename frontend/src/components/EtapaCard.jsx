// ============================================================
// COMPONENTE: EtapaCard — versão final
// Cores automáticas: erro = vermelho, pendente = amarelo, ok = verde
// ============================================================

import React from "react";

export default function EtapaCard({ etapa, resultado, aoExecutar }) {

  const { titulo, icone } = etapa;

  // ------------------------------------------------------------
  // DEFINIÇÃO DA COR DO CARD
  // ------------------------------------------------------------
  let corStatus = "bg-gray-500";

  if (resultado?.status === "erro") corStatus = "bg-red-600";
  else if (resultado?.status === "pendente") corStatus = "bg-yellow-500";
  else if (resultado?.status === "ok") corStatus = "bg-green-600";

  return (
    <div
      className={`rounded-xl shadow-md text-white px-4 py-4 transition-all duration-300 ${corStatus}`}
      style={{ minHeight: "130px" }}
    >
      {/* TÍTULO DO CARD */}
      <div className="flex items-center gap-2 mb-1 text-lg font-bold">
        <span className="text-xl">{icone}</span>
        {titulo}
      </div>

      {/* BOTÃO EXECUTAR */}
      <button
        onClick={aoExecutar}
        className="bg-white/25 hover:bg-white/35 text-white text-sm font-semibold py-1 px-3 rounded-lg w-full transition-all"
      >
        ▶ Executor
      </button>

      {/* STATUS ABAIXO DO BOTÃO */}
      {resultado?.status === "erro" && (
        <div className="mt-2 bg-red-800/40 border border-red-300 rounded-lg p-1.5 text-xs">
          ⚠ Erro detectado
        </div>
      )}

      {resultado?.status === "pendente" && (
        <div className="mt-2 bg-yellow-700/40 border border-yellow-300 rounded-lg p-1.5 text-xs">
          ⏳ Aguardando execução
        </div>
      )}

      {resultado?.status === "ok" && (
        <div className="mt-2 bg-green-800/40 border border-green-300 rounded-lg p-1.5 text-xs">
          ✔ Etapa concluída
        </div>
      )}

      {!resultado && (
        <div className="mt-2 text-xs bg-black/20 rounded p-1.5 text-center">
          Aguardando análise…
        </div>
      )}
    </div>
  );
}
