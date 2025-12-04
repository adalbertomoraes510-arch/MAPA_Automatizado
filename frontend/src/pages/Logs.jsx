import React, { useEffect, useState } from "react";
import axios from "axios";
import { FileSpreadsheet, Paperclip } from "lucide-react";

export default function Logs() {
  const [logs, setLogs] = useState([]);

  useEffect(() => {
    axios
      .get("http://127.0.0.1:8000/logs/emails")
      .then((res) => setLogs(res.data))
      .catch(() => console.error("Erro ao carregar logs"));
  }, []);

  return (
    <div>
      <h2 className="text-3xl font-semibold mb-6 text-gray-800 flex items-center gap-2">
        <FileSpreadsheet className="w-7 h-7 text-blue-600" />
        Logs de E-mails
      </h2>

      <div className="overflow-x-auto shadow-lg rounded-xl border border-gray-200">
        <table className="min-w-full text-sm bg-white">
          <thead className="bg-gray-100 text-gray-600 uppercase text-xs">
            <tr>
              <th className="px-4 py-3 text-left">Data</th>
              <th className="px-4 py-3 text-left">Remetente</th>
              <th className="px-4 py-3 text-left">Assunto</th>
              <th className="px-4 py-3 text-center">Anexo</th>
            </tr>
          </thead>
          <tbody>
            {logs.length > 0 ? (
              logs.map((log, i) => (
                <tr
                  key={i}
                  className={`hover:bg-blue-50 transition ${
                    i % 2 === 0 ? "bg-gray-50" : "bg-white"
                  }`}
                >
                  <td className="px-4 py-2">{log.Data}</td>
                  <td className="px-4 py-2">{log.Remetente}</td>
                  <td className="px-4 py-2">{log.Assunto}</td>
                  <td className="px-4 py-2 text-center">
                    {log.Possui_Anexo === "Sim" ? (
                      <Paperclip className="w-5 h-5 text-green-600 inline" />
                    ) : (
                      "-"
                    )}
                  </td>
                </tr>
              ))
            ) : (
              <tr>
                <td colSpan="4" className="text-center py-6 text-gray-500">
                  Nenhum log encontrado.
                </td>
              </tr>
            )}
          </tbody>
        </table>
      </div>
    </div>
  );
}
