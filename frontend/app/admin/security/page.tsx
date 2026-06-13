import { PageHeader } from "../../../components/PageHeader";

export default function AdminSecurityPage() {
  return (
    <section>
      <PageHeader title="Security Admin" description="Security run history, high severity blockers, and secret scan results." />
      <div className="rounded-md border border-line bg-white p-4 text-sm">No open critical findings.</div>
    </section>
  );
}
