import { useHealthStatus } from "../services/healthService";

export default function HealthStatusCard() {
  const { data, isLoading, isError } = useHealthStatus();

  if (isLoading) {
    return (
      <div className="rounded-lg border border-gray-200 p-4 text-gray-500">
        Checking backend status…
      </div>
    );
  }

  if (isError) {
    return (
      <div className="rounded-lg border border-red-300 bg-red-50 p-4 text-red-700">
        Unable to reach the backend. Is it running?
      </div>
    );
  }

  const isOk = data.status === "ok";

  return (
    <div
      className={`rounded-lg border p-4 ${
        isOk ? "border-green-300 bg-green-50 text-green-800" : "border-yellow-300 bg-yellow-50 text-yellow-800"
      }`}
    >
      <p className="font-semibold">Status: {data.status}</p>
      <p>Database: {data.database}</p>
      <p className="text-sm opacity-75">As of {data.timestamp}</p>
    </div>
  );
}
