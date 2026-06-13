import { describe, expect, test } from "vitest";
import { calculateTotal, isCouponValid } from "./checkout";

describe("checkout calculator", () => {
  test("basic total includes tax", () => {
    expect(calculateTotal({ subtotal: 100, discountPercent: 0, taxPercent: 10, shipping: 0 })).toBe(110);
  });

  test("adds standard shipping", () => {
    expect(calculateTotal({ subtotal: 100, discountPercent: 0, taxPercent: 0, shipping: 5 })).toBe(105);
  });

  test("future coupon is valid", () => {
    expect(isCouponValid("2099-01-01T00:00:00Z", new Date("2026-01-01T00:00:00Z"))).toBe(true);
  });
});
