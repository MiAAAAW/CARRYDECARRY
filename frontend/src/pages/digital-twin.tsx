import { useParams, Link } from "react-router-dom";
import { useCaraDetalle } from "@/hooks/use-cara-detalle";
import { HeaderInfo } from "@/features/twin/header-info";
import { ImagePanel } from "@/features/twin/image-panel";
import { DataPanel } from "@/features/twin/data-panel";

export function DigitalTwin() {
  const { caraId } = useParams<{ caraId: string }>();
  const { data: cara, isLoading, error } = useCaraDetalle(caraId);

  if (isLoading) {
    return <div className="p-6 text-gray-500">Cargando cara...</div>;
  }
  if (error) {
    return <div className="p-6 text-red-500">Error: {(error as Error).message}</div>;
  }
  if (!cara) return null;

  return (
    <div className="flex flex-col h-[calc(100vh-52px)]">
      <div className="bg-white border-b px-4 py-2 flex items-center justify-between">
        <HeaderInfo cara={cara} />
        <div className="flex items-center gap-2">
          {cara.cara_pareja_id && (
            <Link
              to={`/caras/${cara.cara_pareja_id}`}
              className="text-xs bg-gray-100 hover:bg-gray-200 px-3 py-1 rounded"
            >
              Ver Cara {cara.tipo_cara === "A" ? "B" : "A"}
            </Link>
          )}
          <Link
            to="/caras"
            className="text-xs text-gray-500 hover:text-gray-700"
          >
            Volver
          </Link>
        </div>
      </div>

      <div className="flex-1 flex overflow-hidden">
        <div className="w-1/2 border-r overflow-auto bg-gray-100">
          <ImagePanel imgSrc={`/${cara.img_original}`} />
        </div>
        <div className="w-1/2 overflow-auto">
          <DataPanel cara={cara} />
        </div>
      </div>
    </div>
  );
}
