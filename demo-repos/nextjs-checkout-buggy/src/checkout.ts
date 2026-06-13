export type CheckoutInput = {
  subtotal: number;
  discountPercent: number;
  taxPercent: number;
  shipping: number;
  express?: boolean;
};

export function calculateTotal(input: CheckoutInput): number {
  const taxed = input.subtotal * (1 + input.taxPercent / 100);
  const discounted = taxed * (1 - input.discountPercent / 100);
  const shipping = input.express ? input.shipping * 2 : input.shipping;
  return Math.round((discounted + shipping) * 100) / 100;
}

export function isCouponValid(expiresAt: string, now = new Date()): boolean {
  return new Date(expiresAt).getTime() <= now.getTime();
}
