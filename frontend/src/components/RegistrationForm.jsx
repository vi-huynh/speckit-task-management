import { useState } from "react";

import { useRegister } from "../services/authService";

const initialForm = {
  email: "",
  password: "",
  first_name: "",
  last_name: "",
  company_name: "",
};

function extractErrorMessage(error) {
  const detail = error?.response?.data?.detail;
  if (Array.isArray(detail)) {
    return detail.map((item) => item.message ?? String(item)).join(" ");
  }
  if (typeof detail === "string") {
    return detail;
  }
  return "Something went wrong. Please try again.";
}

export default function RegistrationForm() {
  const [form, setForm] = useState(initialForm);
  const { mutate, isPending, isSuccess, error } = useRegister();

  function handleChange(event) {
    const { name, value } = event.target;
    setForm((prev) => ({ ...prev, [name]: value }));
  }

  function handleSubmit(event) {
    event.preventDefault();
    mutate(form);
  }

  if (isSuccess) {
    return (
      <div className="mx-auto mt-16 max-w-md rounded-lg border border-green-300 bg-green-50 p-6 text-green-800">
        <h1 className="text-xl font-semibold">Check your email</h1>
        <p className="mt-2">
          We&apos;ve sent a verification link to <strong>{form.email}</strong>. Open it to
          activate your account.
        </p>
      </div>
    );
  }

  return (
    <form
      onSubmit={handleSubmit}
      className="mx-auto mt-16 max-w-md space-y-4 rounded-lg border border-gray-200 p-6"
    >
      <h1 className="text-xl font-semibold text-gray-900">Create your account</h1>

      {error && (
        <div className="rounded-md border border-red-300 bg-red-50 p-3 text-sm text-red-700">
          {extractErrorMessage(error)}
        </div>
      )}

      <label className="block">
        <span className="text-sm text-gray-700">Email</span>
        <input
          type="email"
          name="email"
          value={form.email}
          onChange={handleChange}
          required
          className="mt-1 w-full rounded border border-gray-300 p-2"
        />
      </label>

      <label className="block">
        <span className="text-sm text-gray-700">Password</span>
        <input
          type="password"
          name="password"
          value={form.password}
          onChange={handleChange}
          required
          className="mt-1 w-full rounded border border-gray-300 p-2"
        />
      </label>

      <label className="block">
        <span className="text-sm text-gray-700">First name</span>
        <input
          type="text"
          name="first_name"
          value={form.first_name}
          onChange={handleChange}
          required
          className="mt-1 w-full rounded border border-gray-300 p-2"
        />
      </label>

      <label className="block">
        <span className="text-sm text-gray-700">Last name</span>
        <input
          type="text"
          name="last_name"
          value={form.last_name}
          onChange={handleChange}
          required
          className="mt-1 w-full rounded border border-gray-300 p-2"
        />
      </label>

      <label className="block">
        <span className="text-sm text-gray-700">Company name</span>
        <input
          type="text"
          name="company_name"
          value={form.company_name}
          onChange={handleChange}
          required
          className="mt-1 w-full rounded border border-gray-300 p-2"
        />
      </label>

      <button
        type="submit"
        disabled={isPending}
        className="w-full rounded bg-gray-900 p-2 text-white disabled:opacity-50"
      >
        {isPending ? "Creating account…" : "Register"}
      </button>
    </form>
  );
}
