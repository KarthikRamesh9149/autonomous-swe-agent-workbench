"use client";

import { FormEvent, useState } from "react";
import { useRouter } from "next/navigation";
import { PageHeader } from "../../components/PageHeader";
import { api } from "../../lib/api";

export default function LoginPage() {
  const router = useRouter();
  const [error, setError] = useState("");
  const [pending, setPending] = useState(false);

  async function submit(event: FormEvent<HTMLFormElement>) {
    event.preventDefault();
    setPending(true);
    setError("");
    const data = new FormData(event.currentTarget);
    try {
      await api("/auth/login", {
        method: "POST",
        body: JSON.stringify({ email: data.get("email"), password: data.get("password") })
      });
      router.push("/dashboard");
      router.refresh();
    } catch {
      setError("Sign-in failed. Check your credentials and try again.");
    } finally {
      setPending(false);
    }
  }

  return (
    <section>
      <PageHeader title="Login" description="Sign in with an account provisioned by your operator." />
      <form className="max-w-md space-y-3 rounded-md border border-line bg-white p-5" onSubmit={submit}>
        <label className="block">Email<input aria-label="Email" autoComplete="username" className="mt-1 w-full rounded-md border border-line px-3 py-2" name="email" required type="email" /></label>
        <label className="block">Password<input aria-label="Password" autoComplete="current-password" className="mt-1 w-full rounded-md border border-line px-3 py-2" minLength={12} name="password" required type="password" /></label>
        {error ? <p aria-live="polite" className="text-red-700" role="alert">{error}</p> : null}
        <button className="rounded-md bg-action px-4 py-2 text-white disabled:opacity-60" disabled={pending} type="submit">{pending ? "Signing in…" : "Sign in"}</button>
      </form>
    </section>
  );
}
