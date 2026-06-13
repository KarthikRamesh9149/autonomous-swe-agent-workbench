import { PageHeader } from "../../components/PageHeader";
import { Stat } from "../../components/Stat";

export default function EvalsPage() {
  return (
    <section>
      <PageHeader title="Evals" description="Mock golden-path evaluation suite, quality metrics, and CI-safe agent checks." />
      <div className="grid grid-cols-4 gap-4">
        <Stat label="Pass rate" value="100%" />
        <Stat label="Security score" value="1.00" />
        <Stat label="Latency score" value="0.95" />
        <Stat label="Cost score" value="1.00" />
      </div>
    </section>
  );
}
