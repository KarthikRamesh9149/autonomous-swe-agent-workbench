import Link from "next/link";
import { PageHeader } from "../../components/PageHeader";
import { repositories } from "../../lib/mockData";

export default function RepositoriesPage() {
  return (
    <section>
      <PageHeader title="Repositories" description="Imported local demo repositories with detected frameworks, commands, and recent agent activity." />
      <div className="space-y-3">
        {repositories.map((repo) => (
          <Link className="block rounded-md border border-line bg-white p-4 hover:border-action" href={`/repositories/${repo.id}`} key={repo.id}>
            <div className="flex items-center justify-between">
              <h3 className="font-semibold">{repo.name}</h3>
              <span className="text-sm text-slate-500">{repo.language} / {repo.framework}</span>
            </div>
            <p className="mt-2 text-sm text-slate-600">{repo.test_command}</p>
          </Link>
        ))}
      </div>
    </section>
  );
}
