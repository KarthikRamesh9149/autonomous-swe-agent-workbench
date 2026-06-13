export type Point = { label: string; value: number };

export function Chart({ data }: { data: Point[] }) {
  const max = Math.max(...data.map((point) => point.value));
  return (
    <div>
      {data.map((point) => (
        <div key={point.label} style={{ width: `${(point.value / max) * 100}%` }}>
          {point.label}: {point.value}
        </div>
      ))}
    </div>
  );
}

export function Dashboard({ data, failed }: { data: Point[]; failed?: boolean }) {
  if (failed) {
    return <p>Loading...</p>;
  }
  return <Chart data={data} />;
}
