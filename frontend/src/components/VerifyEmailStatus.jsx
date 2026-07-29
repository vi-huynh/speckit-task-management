import { useEffect } from "react";

import { useVerifyEmail } from "../services/authService";

function getTokenFromQuery() {
  return new URLSearchParams(window.location.search).get("token");
}

export default function VerifyEmailStatus() {
  const token = getTokenFromQuery();
  const { mutate, isPending, isSuccess, isError, data, error } = useVerifyEmail();

  useEffect(() => {
    if (token) {
      mutate(token);
    }
    // eslint-disable-next-line react-hooks/exhaustive-deps
  }, [token]);

  if (!token) {
    return (
      <div className="mx-auto mt-16 max-w-md rounded-lg border border-red-300 bg-red-50 p-6 text-red-700">
        No verification token provided.
      </div>
    );
  }

  if (isPending) {
    return (
      <div className="mx-auto mt-16 max-w-md rounded-lg border border-gray-200 p-6 text-gray-500">
        Verifying your email…
      </div>
    );
  }

  if (isError) {
    const status = error?.response?.status;
    const message =
      error?.response?.data?.detail ??
      (status === 410
        ? "This verification link has expired."
        : "This verification link is invalid.");
    return (
      <div className="mx-auto mt-16 max-w-md rounded-lg border border-red-300 bg-red-50 p-6 text-red-700">
        {message}
      </div>
    );
  }

  if (isSuccess) {
    return (
      <div className="mx-auto mt-16 max-w-md rounded-lg border border-green-300 bg-green-50 p-6 text-green-800">
        {data.message}
      </div>
    );
  }

  return null;
}
