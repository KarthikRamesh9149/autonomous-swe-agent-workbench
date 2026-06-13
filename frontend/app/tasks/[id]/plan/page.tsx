import { PageHeader } from "../../../../components/PageHeader";

export default function PlanPage() {
  return (
    <section>
      <PageHeader title="Implementation Plan" description="Root cause, tests, files to edit, risks, and rollback plan." />
      <ol className="rounded-md border border-line bg-white p-5 text-sm">
        <li>Add focused regression test for discount before tax.</li>
        <li>Update checkout calculation with discounted subtotal.</li>
        <li>Run targeted and full test suite through the sandbox.</li>
      </ol>
    </section>
  );
}
