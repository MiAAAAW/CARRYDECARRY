import { useQuery } from "@tanstack/react-query";
import { apiFetch } from "@/lib/api-client";
import type { CaraDetalleOut } from "@/types/api";

export function useCaraDetalle(caraId: string | undefined) {
  return useQuery({
    queryKey: ["cara-detalle", caraId],
    queryFn: () => apiFetch<CaraDetalleOut>(`/caras/${caraId}/detalle`),
    enabled: !!caraId,
  });
}
