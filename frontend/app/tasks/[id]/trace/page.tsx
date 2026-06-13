import { PageHeader } from "../../../../components/PageHeader";
import { traceSteps } from "../../../../lib/mockData";

export default function TracePage() {
  return (
    <section>
      <PageHeader title="Agent Trace" description="Traceable agent steps with summaries, tool calls, latency, and approval state." />
      <div className="space-y-3">
        {traceSteps.map(([name, status, summary]) => (
          <div key={name} className="rounded-md border border-line bg-white p-4">
            <div className="flex justify-between"><h3 className="font-semibold">{name}</h3><span>{status}</span></div>
            <p className="mt-2 text-sm text-slate-600">{summary}</p>
          </div>
        ))}
      </div>
    </section>
  );
}
