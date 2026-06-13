import { PageHeader } from "../../../../components/PageHeader";

export default function PrSummaryPage() {
  return (
    <section>
      <PageHeader title="PR Summary" description="Generated title, body, test evidence, security result, risks, and rollback notes." />
      <div className="rounded-md border border-line bg-white p-4">
        <h3 className="font-semibold">Fix checkout discount and tax ordering</h3>
        <p className="mt-2 text-sm text-slate-600">Applies discount before tax, adds regression coverage, and preserves existing checkout tests.</p>
      </div>
    </section>
  );
}
