import { PageHeader } from "../../../../components/PageHeader";

export default function RepairLoopsPage() {
  return (
    <section>
      <PageHeader title="Repair Loops" description="Failure analysis and bounded repair attempts when tests fail." />
      <div className="rounded-md border border-line bg-white p-4 text-sm">No repair loop was required for the current patch.</div>
    </section>
  );
}
