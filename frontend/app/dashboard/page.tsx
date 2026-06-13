import { PageHeader } from "../../components/PageHeader";
import { Stat } from "../../components/Stat";

export default function DashboardPage() {
  const stats = [
    ["Repositories", "4"],
    ["Open tasks", "3"],
    ["Patch success", "82%"],
    ["Test pass rate", "91%"],
    ["Security pass", "100%"],
    ["Approval rate", "67%"],
    ["Avg repair loops", "0.7"],
    ["Avg cost", "$0.12"]
  ];
  return (
    <section>
      <PageHeader title="Dashboard" description="Operational metrics for controlled agent runs, tests, security checks, reviews, and evals." />
      <div className="grid grid-cols-4 gap-4">
        {stats.map(([label, value]) => <Stat key={label} label={label} value={value} />)}
      </div>
    </section>
  );
}
