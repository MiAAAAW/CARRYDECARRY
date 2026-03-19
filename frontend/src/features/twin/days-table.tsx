import type { DiaOut, CeldaOut, MesLateralOut } from "@/types/api";
import { cn } from "@/lib/utils";

interface Props {
  dias: DiaOut[];
  mesesLaterales: MesLateralOut[];
}

function getCellBg(celda: CeldaOut): string {
  if (celda.estado === "tapado_sello") return "bg-purple-100 text-purple-700";
  if (celda.estado === "vacio") return "";
  if (celda.estado === "ilegible") return "bg-red-100 text-red-700";
  if (celda.confianza === null) return "";
  if (celda.confianza >= 0.85) return "bg-green-50 text-gray-900";
  if (celda.confianza >= 0.50) return "bg-yellow-50 text-gray-900";
  return "bg-red-50 text-red-800";
}

function formatTime(celda: CeldaOut): string {
  if (celda.tipo_campo === "firma") {
    if (celda.firma_presente === true) return "\u2718";
    return "";
  }
  if (!celda.valor_crudo) return "";
  const raw = celda.valor_crudo;
  if (raw.length === 4) return `${raw.slice(0, 2)}:${raw.slice(2)}`;
  return raw;
}

const CAMPO_ORDER = [
  "manana_entrada",
  "manana_salida",
  "tarde_entrada",
  "tarde_salida",
  "firma_entrada",
  "firma_salida",
] as const;

export function DaysTable({ dias, mesesLaterales }: Props) {
  const sortedDias = [...dias].sort((a, b) => a.dia_orden - b.dia_orden);
  const sortedMeses = [...mesesLaterales].sort((a, b) => a.posicion - b.posicion);
  const borderStyle = "1px solid #aaa";
  const totalCols = 1 + 6 + 1; // dia + 6 campos + mes lateral

  // Build a map: dia_numero -> which mes lateral starts here and how many rows it spans
  const mesSpanMap = new Map<number, { texto: string; rowSpan: number }>();
  for (const mes of sortedMeses) {
    if (mes.dia_desde == null || mes.dia_hasta == null) continue;
    const rowCount = sortedDias.filter(
      (d) => d.dia_numero >= mes.dia_desde! && d.dia_numero <= mes.dia_hasta!,
    ).length;
    if (rowCount > 0) {
      mesSpanMap.set(mes.dia_desde, {
        texto: mes.mes_texto ?? "",
        rowSpan: rowCount,
      });
    }
  }

  // Track last day of each mes EXCEPT the very last one (separator only between meses)
  const mesLastDay = new Set<number>();
  if (sortedMeses.length > 1) {
    for (let i = 0; i < sortedMeses.length - 1; i++) {
      const mes = sortedMeses[i];
      if (mes.dia_hasta != null) mesLastDay.add(mes.dia_hasta);
    }
  }

  // Track which dias are "inside" a mes span (so we skip rendering td for them)
  const diasInsideMes = new Set<number>();
  for (const mes of sortedMeses) {
    if (mes.dia_desde == null || mes.dia_hasta == null) continue;
    for (let d = mes.dia_desde + 1; d <= mes.dia_hasta; d++) {
      diasInsideMes.add(d);
    }
  }

  return (
    <div className="bg-white overflow-hidden">
      <table className="w-full text-sm border-collapse" style={{ border: borderStyle }}>
        <thead>
          <tr className="bg-gray-100">
            <th rowSpan={2} className="w-10" style={{ border: borderStyle }} />
            <th colSpan={2} className="px-1 py-1 font-black text-gray-800 text-center text-base" style={{ border: borderStyle }}>
              MAÑANA
            </th>
            <th colSpan={2} className="px-1 py-1 font-black text-gray-800 text-center text-base" style={{ border: borderStyle }}>
              TARDE
            </th>
            <th colSpan={2} className="px-1 py-1 font-black text-gray-800 text-center text-base" style={{ border: borderStyle }}>
              FIRMA
            </th>
            <th rowSpan={2} className="w-8" style={{ border: borderStyle }} />
          </tr>
          <tr className="bg-gray-100">
            {["ENTRADA", "SALIDA", "ENTRADA", "SALIDA", "ENTRADA", "SALIDA"].map((label, i) => (
              <th key={i} className="px-1 py-1 font-semibold text-gray-600 text-center text-xs" style={{ border: borderStyle }}>
                {label}
              </th>
            ))}
          </tr>
        </thead>
        <tbody>
          {sortedDias.map((dia) => {
            const celdasMap = new Map(dia.celdas.map((c) => [c.campo, c]));
            const isVacaciones = dia.fila_estado === "vacaciones";
            const rowBg = isVacaciones ? "bg-purple-50" : "";
            const mesStart = mesSpanMap.get(dia.dia_numero);
            const skipMesCol = diasInsideMes.has(dia.dia_numero);
            const isMesBoundary = mesLastDay.has(dia.dia_numero);
            const cellBorder = isMesBoundary
              ? { ...{ border: borderStyle }, borderBottom: "3px solid #333" }
              : { border: borderStyle };

            return (
              <tr key={dia.id} className={cn("hover:bg-blue-50/30", rowBg)}>
                <td
                  className="px-2 py-1.5 font-mono font-black text-gray-800 text-center text-base"
                  style={cellBorder}
                >
                  {dia.dia_numero}
                </td>
                {CAMPO_ORDER.map((campo) => {
                  const celda = celdasMap.get(campo);
                  if (!celda) {
                    return <td key={campo} style={cellBorder} />;
                  }
                  const val = formatTime(celda);
                  const isFirma = celda.tipo_campo === "firma";
                  return (
                    <td
                      key={campo}
                      className={cn(
                        "px-1 py-1.5 text-center font-mono cursor-pointer",
                        isFirma ? "text-lg" : "text-sm",
                        getCellBg(celda),
                      )}
                      style={cellBorder}
                      title={[
                        campo,
                        celda.valor_crudo ? `valor: ${celda.valor_crudo}` : null,
                        celda.confianza != null ? `conf: ${Math.round(celda.confianza * 100)}%` : null,
                        `estado: ${celda.estado}`,
                      ].filter(Boolean).join(" | ")}
                    >
                      {val}
                    </td>
                  );
                })}
                {/* Mes lateral column */}
                {mesStart ? (
                  <td
                    rowSpan={mesStart.rowSpan}
                    className="text-center align-middle bg-gray-50 w-8"
                    style={{ border: borderStyle }}
                  >
                    <span
                      className="text-xs font-bold text-gray-600 uppercase whitespace-nowrap"
                      style={{ writingMode: "vertical-rl", transform: "rotate(180deg)" }}
                    >
                      {mesStart.texto}
                    </span>
                  </td>
                ) : !skipMesCol && !mesSpanMap.has(dia.dia_numero) ? (
                  <td style={{ border: borderStyle }} />
                ) : null}
              </tr>
            );
          })}
        </tbody>
      </table>
    </div>
  );
}
