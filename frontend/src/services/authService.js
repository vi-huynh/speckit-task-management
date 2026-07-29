import { useMutation } from "@tanstack/react-query";

import { apiClient } from "./apiClient";

async function registerAccount(payload) {
  const { data } = await apiClient.post("/api/v1/auth/register", payload);
  return data;
}

export function useRegister() {
  return useMutation({
    mutationFn: registerAccount,
  });
}

async function verifyEmail(token) {
  const { data } = await apiClient.post("/api/v1/auth/verify-email", { token });
  return data;
}

export function useVerifyEmail() {
  return useMutation({
    mutationFn: verifyEmail,
  });
}
