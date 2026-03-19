import { useState } from "react";
import { Link } from "react-router-dom";
import { useCaras } from "@/hooks/use-caras";
import { ConfidenceBadge } from "@/components/confidence-badge";
import { EstadoBadge } from "@/components/estado-badge";

export function CarasList() {
  const [page, setPage] = useState(1);
  const { data, isLoading, error } = useCaras(page, 20);

  if (isLoading) return <div className="p-6 text-gray-500">Cargando...</div>;
  if (error) return <div className="p-6 text-red-500">Error: {(error as Error).message}</div>;
  if (!data) return null;

  return (
    <div className="p-6">
      <div className="flex items-center justify-between mb-4">
        <h1 className="text-xl font-bold text-gray-900">
          Caras ({data.total})
        </h1>
      </div>

      <div className="bg-white rounded-lg border border-gray-200 overflow-hidden">
        <table className="w-full text-sm">
          <thead className="bg-gray-50 text-left">
            <tr>
              <th className="px-4 py-3 font-medium text-gray-500">Pag</th>
              <th className="px-4 py-3 font-medium text-gray-500">Tipo</th>
              <th className="px-4 py-3 font-medium text-gray-500">Estado</th>
              <th className="px-4 py-3 font-medium text-gray-500">Confianza</th>
              <th className="px-4 py-3 font-medium text-gray-500">Revision</th>
              <th className="px-4 py-3 font-medium text-gray-500"></th>
            </tr>
          </thead>
          <tbody className="divide-y divide-gray-100">
            {data.items.map((cara) => (
              <tr key={cara.id} className="hover:bg-gray-50">
                <td className="px-4 py-3">{cara.pagina_pdf}</td>
                <td className="px-4 py-3">
                  <span className={`font-mono font-bold ${cara.tipo_cara === "A" ? "text-blue-600" : "text-orange-600"}`}>
                    {cara.tipo_cara ?? "?"}
                  </span>
                </td>
                <td className="px-4 py-3">
                  <EstadoBadge estado={cara.estado} />
                </td>
                <td className="px-4 py-3">
                  <ConfidenceBadge value={cara.confianza_gral} />
                </td>
                <td className="px-4 py-3">
                  {cara.requiere_revision && (
                    <span className="text-xs bg-red-100 text-red-700 px-2 py-0.5 rounded">
                      Pendiente
                    </span>
                  )}
                </td>
                <td className="px-4 py-3">
                  <Link
                    to={`/caras/${cara.id}`}
                    className="text-blue-600 hover:text-blue-800 text-xs font-medium"
                  >
                    Ver Twin
                  </Link>
                </td>
              </tr>
            ))}
          </tbody>
        </table>
      </div>

      {data.pages > 1 && (
        <div className="flex items-center gap-2 mt-4 justify-center">
          <button
            onClick={() => setPage((p) => Math.max(1, p - 1))}
            disabled={page === 1}
            className="px-3 py-1 text-sm border rounded disabled:opacity-50"
          >
            Anterior
          </button>
          <span className="text-sm text-gray-500">
            Pag {page} de {data.pages}
          </span>
          <button
            onClick={() => setPage((p) => Math.min(data.pages, p + 1))}
            disabled={page === data.pages}
            className="px-3 py-1 text-sm border rounded disabled:opacity-50"
          >
            Siguiente
          </button>
        </div>
      )}
    </div>
  );
}
