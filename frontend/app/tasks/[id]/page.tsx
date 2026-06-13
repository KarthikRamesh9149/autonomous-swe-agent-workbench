import Link from "next/link";
import { PageHeader } from "../../../components/PageHeader";
import { tasks } from "../../../lib/mockData";

const tabs = ["plan", "files", "trace", "diff", "tests", "repair-loops", "security", "pr-summary", "review"];

export default async function TaskDetail({ params }: { params: Promise<{ id: string }> }) {
  const resolvedParams = await params;
  const task = tasks.find((item) => item.id === resolvedParams.id) ?? tasks[0];
  return (
    <section>
      <PageHeader title={task.title} description={task.description} />
      <div className="rounded-md border border-line bg-white p-4">
        <p className="text-sm">Status: <strong>{task.status}</strong> Priority: <strong>{task.priority}</strong></p>
        <div className="mt-4 flex flex-wrap gap-2">
          {tabs.map((tab) => <Link key={tab} href={`/tasks/${task.id}/${tab}`} className="rounded-md border border-line px-3 py-2 text-sm hover:bg-panel">{tab}</Link>)}
        </div>
      </div>
    </section>
  );
}
