import type { CaraDetalleOut } from "@/types/api";
import { ConfidenceBadge } from "@/components/confidence-badge";
import { EstadoBadge } from "@/components/estado-badge";

interface Props {
  cara: CaraDetalleOut;
}

export function HeaderInfo({ cara }: Props) {
  const emp = cara.empleado;
  const per = cara.periodo;
  const ident = cara.identificacion;

  return (
    <div className="flex items-center gap-4 text-sm">
      <div className="flex items-center gap-2">
        <span className={`font-mono font-bold text-lg ${cara.tipo_cara === "A" ? "text-blue-600" : "text-orange-600"}`}>
          Cara {cara.tipo_cara}
        </span>
        {ident && (
          <span className="text-gray-500">
            Tarjeta #{ident.tarjeta_numero}
          </span>
        )}
      </div>
      {emp && (
        <span className="font-medium text-gray-900">
          {emp.apellidos_nombres}
        </span>
      )}
      {emp && (
        <span className="text-gray-500">{emp.cargo}</span>
      )}
      {per && (
        <span className="text-gray-400">
          {per.rango_raw}
        </span>
      )}
      <EstadoBadge estado={cara.estado} />
      <ConfidenceBadge value={cara.confianza_gral} />
    </div>
  );
}
