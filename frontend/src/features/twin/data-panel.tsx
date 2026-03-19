import { useRef, useEffect, useState } from "react";
import type { CaraDetalleOut } from "@/types/api";
import { CardHeader } from "@/features/twin/card-header";
import { DaysTable } from "@/features/twin/days-table";

interface Props {
  cara: CaraDetalleOut;
}

export function DataPanel({ cara }: Props) {
  const containerRef = useRef<HTMLDivElement>(null);
  const cardRef = useRef<HTMLDivElement>(null);
  const [scale, setScale] = useState(1);

  useEffect(() => {
    function recalc() {
      const container = containerRef.current;
      const card = cardRef.current;
      if (!container || !card) return;

      card.style.transform = "scale(1)";
      const containerH = container.clientHeight;
      const cardH = card.scrollHeight;

      if (cardH > containerH) {
        setScale(Math.max(0.4, containerH / cardH));
      } else {
        setScale(1);
      }
    }

    recalc();
    window.addEventListener("resize", recalc);
    return () => window.removeEventListener("resize", recalc);
  }, [cara]);

  return (
    <div ref={containerRef} className="h-full overflow-hidden flex items-start justify-center p-3">
      <div
        ref={cardRef}
        className="bg-white origin-top"
        style={{
          transform: `scale(${scale})`,
          width: `${100 / scale}%`,
          maxWidth: `${100 / scale}%`,
          border: "2px solid #555",
          borderRadius: "4px",
        }}
      >
        {/* Header section (inside the card) */}
        <CardHeader cara={cara} />

        {/* Days table (seamless, no gap) */}
        <DaysTable dias={cara.dias} mesesLaterales={cara.meses_laterales} />

        {/* Footer campos */}
        {cara.footer_campos.length > 0 && (
          <table className="w-full text-sm border-collapse">
            <thead>
              <tr className="bg-gray-50">
                {cara.footer_campos.map((fc) => (
                  <th
                    key={fc.id}
                    className="px-3 py-2 font-bold text-gray-800 text-center uppercase"
                    style={{ border: "1px solid #aaa" }}
                  >
                    {fc.campo === "firma_responsable" ? "FIRMA RESP." : fc.campo.toUpperCase()}
                  </th>
                ))}
              </tr>
            </thead>
            <tbody>
              <tr>
                {cara.footer_campos.map((fc) => (
                  <td
                    key={fc.id}
                    className="px-3 text-center text-gray-700 align-top"
                    style={{ border: "1px solid #aaa", height: "50px" }}
                  >
                    {fc.valor_raw ?? ""}
                  </td>
                ))}
              </tr>
            </tbody>
          </table>
        )}

        {/* Sellos indicator */}
        {cara.sellos.length > 0 && (
          <div className="bg-purple-50 p-2 text-sm border-t" style={{ borderColor: "#aaa" }}>
            {cara.sellos.map((s) => (
              <div key={s.id} className="flex items-center gap-2 justify-center">
                <span className="font-medium text-purple-700">{s.sello_texto}</span>
                <span className="text-purple-500 text-xs">
                  dias {s.dia_desde}—{s.dia_hasta}
                </span>
              </div>
            ))}
          </div>
        )}
      </div>
    </div>
  );
}
