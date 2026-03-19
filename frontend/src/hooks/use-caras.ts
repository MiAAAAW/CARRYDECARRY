import { useQuery } from "@tanstack/react-query";
import { apiFetch } from "@/lib/api-client";
import type { PaginatedResponse, CaraListOut } from "@/types/api";

export function useCaras(page = 1, pageSize = 20) {
  return useQuery({
    queryKey: ["caras", page, pageSize],
    queryFn: () =>
      apiFetch<PaginatedResponse<CaraListOut>>(
        `/caras?page=${page}&page_size=${pageSize}`,
      ),
  });
}
