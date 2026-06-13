import Link from "next/link";
import { PageHeader } from "../../components/PageHeader";
import { tasks } from "../../lib/mockData";

export default function TasksPage() {
  return (
    <section>
      <PageHeader title="Tasks" description="GitHub-style issues moving through scan, patch, test, repair, security, and human approval." />
      <div className="space-y-3">
        {tasks.map((task) => (
          <Link key={task.id} href={`/tasks/${task.id}`} className="block rounded-md border border-line bg-white p-4 hover:border-action">
            <div className="flex justify-between gap-3">
              <h3 className="font-semibold">{task.title}</h3>
              <span className="text-sm text-action">{task.status}</span>
            </div>
            <p className="mt-2 text-sm text-slate-600">{task.description}</p>
          </Link>
        ))}
      </div>
    </section>
  );
}
