import Link from "next/link";
import { Activity, GitBranch, ListChecks, ShieldCheck, UserCheck } from "lucide-react";

const links = [
  ["/dashboard", "Dashboard", Activity],
  ["/repositories", "Repositories", GitBranch],
  ["/tasks", "Tasks", ListChecks],
  ["/evals", "Evals", ShieldCheck],
  ["/admin/metrics", "Admin", UserCheck]
] as const;

export function Nav() {
  return (
    <aside className="min-h-screen border-r border-line bg-white px-4 py-5">
      <div className="mb-8">
        <p className="text-sm font-semibold uppercase tracking-wide text-action">Workbench</p>
        <h1 className="text-xl font-semibold">Autonomous SWE Agent</h1>
      </div>
      <nav className="space-y-1">
        {links.map(([href, label, Icon]) => (
          <Link key={href} href={href} className="flex items-center gap-2 rounded-md px-3 py-2 text-sm hover:bg-panel">
            <Icon size={16} /> {label}
          </Link>
        ))}
      </nav>
    </aside>
  );
}
