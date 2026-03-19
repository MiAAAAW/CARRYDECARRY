import type { CaraDetalleOut } from "@/types/api";
import { ConfidenceBadge } from "@/components/confidence-badge";

interface Props {
  cara: CaraDetalleOut;
}

export function CardHeader({ cara }: Props) {
  const ident = cara.identificacion;
  const per = cara.periodo;
  const emp = cara.empleado;

  return (
    <table className="w-full bg-white text-sm border-collapse">
      <tbody>
        {/* Row 1: Institution | Tarjeta N° */}
        <tr>
          <td
            className="text-center py-3 px-4 align-middle"
            style={{ border: "2px solid #555", width: "60%" }}
          >
            <div className="font-black text-base">MINISTERIO PUBLICO</div>
            <div className="font-bold text-sm">FISCALIA DE LA NACION</div>
            <div className="text-xs text-gray-500">DISTRITO FISCAL PUNO</div>
          </td>
          <td
            className="text-center py-3 px-3 align-middle"
            style={{ border: "2px solid #555", width: "40%" }}
          >
            <div className="text-sm text-gray-500">Tarjeta</div>
            <div>
              <span className="text-xl font-semibold align-middle">N° </span>
              <span className="font-black align-middle" style={{ fontSize: "3rem", lineHeight: 1 }}>
                {ident?.tarjeta_numero ?? "—"}
              </span>
            </div>
            <div className="text-xs text-gray-500 mt-1">SEDE:</div>
            <div className="font-bold text-base">{ident?.codigo_rams ?? "—"}</div>
          </td>
        </tr>

        {/* Row 2: Periodo */}
        <tr>
          <td
            colSpan={2}
            className="text-center py-2 px-4"
            style={{ border: "2px solid #555" }}
          >
            <span className="text-sm text-gray-500">PERIODO - </span>
            <span className="font-black text-lg">{per?.periodo_anio ?? "—"}</span>
            <div className="font-bold text-lg">{per?.rango_raw ?? "—"}</div>
          </td>
        </tr>

        {/* Row 3: Apellidos y Nombres */}
        <tr>
          <td
            colSpan={2}
            className="py-2 px-4"
            style={{ border: "2px solid #555" }}
          >
            <div className="text-[10px] text-gray-400 uppercase">Apellidos y Nombres:</div>
            <div className="text-center mt-1">
              <span className="font-black text-xl">{emp?.apellidos_nombres ?? "—"}</span>
              <ConfidenceBadge value={emp?.conf_nombre ?? null} className="ml-2" />
            </div>
          </td>
        </tr>

        {/* Row 4: Cargo | D. Leg (rowspan 2) */}
        <tr>
          <td
            colSpan={1}
            className="py-2 px-4"
            style={{ border: "2px solid #555" }}
          >
            <div className="text-[10px] text-gray-400 uppercase">Cargo:</div>
            <div className="text-center mt-1">
              <span className="font-bold text-lg">{emp?.cargo ?? "—"}</span>
              <ConfidenceBadge value={emp?.conf_cargo ?? null} className="ml-2" />
            </div>
          </td>
          <td
            rowSpan={2}
            className="text-center align-middle bg-gray-50"
            style={{ border: "2px solid #555", width: "40px" }}
          >
            <span
              className="text-xs text-gray-500 font-medium whitespace-nowrap"
              style={{ writingMode: "vertical-rl", transform: "rotate(180deg)" }}
            >
              {emp?.regimen_laboral ?? ""}
            </span>
          </td>
        </tr>

        {/* Row 5: Dependencia */}
        <tr>
          <td
            className="py-2 px-4"
            style={{ border: "2px solid #555" }}
          >
            <div className="text-[10px] text-gray-400 uppercase">Dependencia:</div>
            <div className="text-center mt-1">
              <span className="font-bold text-lg">{emp?.dependencia ?? "—"}</span>
              <ConfidenceBadge value={emp?.conf_dependencia ?? null} className="ml-2" />
            </div>
          </td>
        </tr>
      </tbody>
    </table>
  );
}
