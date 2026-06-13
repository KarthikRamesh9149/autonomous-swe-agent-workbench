import { PageHeader } from "../../../components/PageHeader";
import { repositories } from "../../../lib/mockData";

export default async function RepositoryDetail({ params }: { params: Promise<{ id: string }> }) {
  const resolvedParams = await params;
  const repo = repositories.find((item) => item.id === resolvedParams.id) ?? repositories[0];
  return (
    <section>
      <PageHeader title={repo.name} description="Repository scan, file explorer, commands, and recent tasks." />
      <div className="grid grid-cols-[320px_1fr] gap-4">
        <div className="rounded-md border border-line bg-white p-4">
          <h3 className="font-semibold">File tree</h3>
          <ul className="mt-3 space-y-1 text-sm">
            <li>src/checkout.ts</li>
            <li>src/checkout.test.ts</li>
            <li>package.json</li>
            <li>README.md</li>
          </ul>
        </div>
        <div className="rounded-md border border-line bg-white p-4">
          <h3 className="font-semibold">Commands</h3>
          <dl className="mt-3 grid grid-cols-2 gap-3 text-sm">
            <dt>Test</dt><dd>{repo.test_command}</dd>
            <dt>Build</dt><dd>{repo.build_command || "not configured"}</dd>
            <dt>Lint</dt><dd>{repo.lint_command}</dd>
            <dt>Security</dt><dd>{repo.security_commands.join(", ")}</dd>
          </dl>
        </div>
      </div>
    </section>
  );
}
