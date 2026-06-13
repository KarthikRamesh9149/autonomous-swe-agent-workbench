import { PageHeader } from "../../../../components/PageHeader";

export default function FilesPage() {
  return (
    <section>
      <PageHeader title="Files Inspected" description="Relevant files selected by deterministic scan and AI ranking." />
      <div className="rounded-md border border-line bg-white p-4 text-sm">
        <p>src/checkout.ts - calculation logic</p>
        <p>src/checkout.test.ts - unit tests</p>
      </div>
    </section>
  );
}
