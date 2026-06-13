import { PageHeader } from "../../../../components/PageHeader";

export default function TestsPage() {
  return (
    <section>
      <PageHeader title="Tests" description="Sandboxed command history with stdout, stderr, pass counts, and duration." />
      <div className="rounded-md border border-line bg-white p-4">
        <h3 className="font-semibold">npm test</h3>
        <p className="mt-2 text-sm text-action">passed - 4 passed, 0 failed - 812ms</p>
        <pre className="mt-3 bg-panel p-3 text-sm">vitest run completed successfully</pre>
      </div>
    </section>
  );
}
