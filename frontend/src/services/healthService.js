import { useQuery } from "@tanstack/react-query";

import { apiClient } from "./apiClient";

async function fetchHealthStatus() {
  const { data } = await apiClient.get("/api/v1/health");
  return data;
}

export function useHealthStatus() {
  return useQuery({
    queryKey: ["health"],
    queryFn: fetchHealthStatus,
    retry: false,
    refetchInterval: 10000,
  });
}
