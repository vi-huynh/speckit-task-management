import HealthStatusCard from "./components/HealthStatusCard";
import RegistrationForm from "./components/RegistrationForm";
import VerifyEmailStatus from "./components/VerifyEmailStatus";

export default function App() {
  const path = window.location.pathname;

  if (path === "/register") {
    return (
      <main className="min-h-screen bg-gray-100 p-8">
        <RegistrationForm />
      </main>
    );
  }

  if (path === "/verify-email") {
    return (
      <main className="min-h-screen bg-gray-100 p-8">
        <VerifyEmailStatus />
      </main>
    );
  }

  return (
    <main className="min-h-screen bg-gray-100 p-8">
      <h1 className="mb-4 text-2xl font-bold text-gray-900">Task Management</h1>
      <HealthStatusCard />
    </main>
  );
}
