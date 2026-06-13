import { PageHeader } from "../../../components/PageHeader";

export default function AuditLogsPage() {
  return (
    <section>
      <PageHeader title="Audit Logs" description="Admin-only audit trail for auth, repo imports, sandbox commands, scans, and review decisions." />
      <div className="rounded-md border border-line bg-white p-4 text-sm">auth.login - admin@example.com - local development</div>
    </section>
  );
}
