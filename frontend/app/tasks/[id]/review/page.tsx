import { PageHeader } from "../../../../components/PageHeader";

export default function ReviewPage() {
  return (
    <section>
      <PageHeader title="Review" description="PR summary, AI review, risk notes, reviewer notes, and approval decisions." />
      <div className="rounded-md border border-line bg-white p-4">
        <h3 className="font-semibold">AI code review</h3>
        <p className="mt-2 text-sm text-slate-600">Patch is targeted and test-backed. Human review is required before final approval.</p>
        <div className="mt-4 flex gap-2">
          <button className="rounded-md bg-action px-4 py-2 text-white">Approve</button>
          <button className="rounded-md border border-line px-4 py-2">Request changes</button>
          <button className="rounded-md border border-risk px-4 py-2 text-risk">Reject</button>
        </div>
      </div>
    </section>
  );
}
