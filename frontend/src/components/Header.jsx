import React from "react";

export default function Header() {
  return (
    <header className="bg-white shadow-md h-16 flex items-center justify-between px-6 border-b border-gray-200">
      <h1 className="text-lg font-semibold text-gray-700">
        Painel de Controle — <span className="text-blue-600">MAPA Automatizado</span>
      </h1>
      <div className="text-sm text-gray-500">{new Date().toLocaleDateString("pt-BR")}</div>
    </header>
  );
}
