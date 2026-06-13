import { describe, expect, test } from "vitest";
import { Chart } from "./Dashboard";

describe("dashboard chart", () => {
  test("renders non-empty data", () => {
    const element = Chart({ data: [{ label: "Open", value: 2 }] });
    expect(element.props.children).toHaveLength(1);
  });

  test("empty data should not crash", () => {
    const element = Chart({ data: [] });
    expect(element.props.children).toHaveLength(0);
  });
});
