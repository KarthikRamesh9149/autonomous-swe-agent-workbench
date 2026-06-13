import Link from "next/link";

export default function NotFound() {
  return (
    <div className="rounded-md border border-line bg-white p-5">
      <h2 className="font-semibold">Workbench route not found</h2>
      <p className="mt-2 text-sm text-slate-600">The requested local view does not exist.</p>
      <Link className="mt-4 inline-block rounded-md bg-action px-4 py-2 text-white" href="/dashboard">
        Return to dashboard
      </Link>
    </div>
  );
}
