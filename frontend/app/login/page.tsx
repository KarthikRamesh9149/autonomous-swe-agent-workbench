import { PageHeader } from "../../components/PageHeader";

export default function LoginPage() {
  return (
    <section>
      <PageHeader title="Login" description="Use a seeded local user or register a new account against the FastAPI backend." />
      <form className="max-w-md space-y-3 rounded-md border border-line bg-white p-5">
        <input className="w-full rounded-md border border-line px-3 py-2" defaultValue="admin@example.com" />
        <input className="w-full rounded-md border border-line px-3 py-2" defaultValue="local-demo-password" type="password" />
        <button className="rounded-md bg-action px-4 py-2 text-white" type="button">Sign in</button>
      </form>
    </section>
  );
}
