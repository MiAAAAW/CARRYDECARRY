import { cn } from "@/lib/utils";

const COLORS: Record<string, string> = {
  pendiente: "bg-gray-100 text-gray-600",
  completado: "bg-green-100 text-green-700",
  ocr_completado: "bg-blue-100 text-blue-700",
  validado: "bg-green-100 text-green-700",
  revision_humana: "bg-yellow-100 text-yellow-700",
  error: "bg-red-100 text-red-700",
  ok: "bg-green-100 text-green-700",
  con_datos: "bg-blue-100 text-blue-700",
  vacio: "bg-gray-100 text-gray-500",
  vacaciones: "bg-purple-100 text-purple-700",
  tapado_sello: "bg-purple-100 text-purple-700",
  ilegible: "bg-red-100 text-red-700",
  con_dato: "bg-blue-100 text-blue-700",
};

interface Props {
  estado: string;
  className?: string;
}

export function EstadoBadge({ estado, className }: Props) {
  const color = COLORS[estado] ?? "bg-gray-100 text-gray-600";
  return (
    <span className={cn("text-xs px-2 py-0.5 rounded capitalize", color, className)}>
      {estado.replace(/_/g, " ")}
    </span>
  );
}
