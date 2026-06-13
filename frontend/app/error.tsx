"use client";

export default function ErrorPage({
  error,
  reset
}: {
  error: Error & { digest?: string };
  reset: () => void;
}) {
  return (
    <div className="rounded-md border border-risk bg-white p-5">
      <h2 className="font-semibold text-risk">Workbench view failed</h2>
      <p className="mt-2 text-sm text-slate-600">{error.message}</p>
      <button className="mt-4 rounded-md bg-action px-4 py-2 text-white" onClick={reset} type="button">
        Retry
      </button>
    </div>
  );
}
