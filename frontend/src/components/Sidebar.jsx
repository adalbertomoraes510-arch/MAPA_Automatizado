import React from "react";
import { Link, useLocation } from "react-router-dom";
import { LayoutDashboard, FileText } from "lucide-react";

export default function Sidebar() {
  const location = useLocation();
  const active = (path) =>
    location.pathname === path
      ? "bg-blue-600 text-white"
      : "text-gray-700 hover:bg-blue-50";

  return (
    <aside className="w-64 bg-white shadow-xl flex flex-col border-r border-gray-200">
      <div className="px-6 py-5 border-b bg-gradient-to-r from-blue-600 to-blue-700 text-white font-semibold text-xl">
        MAPA Automatizado
      </div>

      <nav className="flex-1 p-4 space-y-2">
        <Link
          to="/"
          className={`flex items-center gap-3 px-3 py-2 rounded-md ${active("/")}`}
        >
          <LayoutDashboard className="w-5 h-5" /> Etapas
        </Link>

        <Link
          to="/logs"
          className={`flex items-center gap-3 px-3 py-2 rounded-md ${active("/logs")}`}
        >
          <FileText className="w-5 h-5" /> Logs de E-mail
        </Link>
      </nav>
    </aside>
  );
}
