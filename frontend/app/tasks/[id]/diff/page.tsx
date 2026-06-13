import { PageHeader } from "../../../../components/PageHeader";
import { diff } from "../../../../lib/mockData";

export default function DiffPage() {
  return (
    <section>
      <PageHeader title="Patch Diff" description="Unified diff, files changed, line counts, status, and export action." />
      <pre className="rounded-md border border-line bg-white p-4 text-sm">{diff}</pre>
    </section>
  );
}
