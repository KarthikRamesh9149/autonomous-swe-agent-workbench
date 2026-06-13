import Link from "next/link";
import { PageHeader } from "../../../components/PageHeader";
import { Stat } from "../../../components/Stat";

export default function AdminMetricsPage() {
  return (
    <section>
      <PageHeader title="Admin Metrics" description="Operational quality, review, test, security, and cost metrics." />
      <div className="mb-4 flex gap-2 text-sm">
        <Link className="rounded-md border border-line px-3 py-2" href="/admin/audit-logs">Audit logs</Link>
        <Link className="rounded-md border border-line px-3 py-2" href="/admin/security">Security</Link>
      </div>
      <div className="grid grid-cols-3 gap-4">
        <Stat label="Total repositories" value="4" />
        <Stat label="Completed patches" value="12" />
        <Stat label="Avg time to patch" value="43s" />
      </div>
    </section>
  );
}
