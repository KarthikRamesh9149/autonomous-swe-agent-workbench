import { PageHeader } from "../../../../components/PageHeader";

export default function SecurityPage() {
  return (
    <section>
      <PageHeader title="Security" description="Secret scan, dependency checks, static findings, and approval blockers." />
      <div className="rounded-md border border-line bg-white p-4">
        <p className="font-semibold text-action">No critical or secret findings</p>
        <p className="mt-2 text-sm text-slate-600">Local secret scanner passed. Semgrep, Bandit, and npm audit are run when available.</p>
      </div>
    </section>
  );
}
