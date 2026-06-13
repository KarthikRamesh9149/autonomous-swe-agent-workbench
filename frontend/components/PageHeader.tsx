export function PageHeader({ title, description }: { title: string; description: string }) {
  return (
    <header className="mb-6">
      <h2 className="text-2xl font-semibold">{title}</h2>
      <p className="mt-1 max-w-3xl text-sm text-slate-600">{description}</p>
    </header>
  );
}
