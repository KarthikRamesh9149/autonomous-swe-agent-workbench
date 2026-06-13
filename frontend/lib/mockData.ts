import type { Repository, Task } from "./api";

export const repositories: Repository[] = [
  {
    id: "checkout",
    name: "nextjs-checkout-buggy",
    path: "demo-repos/nextjs-checkout-buggy",
    language: "typescript",
    framework: "nextjs",
    test_command: "npm test",
    build_command: "npm run build",
    lint_command: "npm run typecheck",
    security_commands: ["npm audit"]
  },
  {
    id: "fastapi",
    name: "fastapi-todo-buggy",
    path: "demo-repos/fastapi-todo-buggy",
    language: "python",
    framework: "fastapi",
    test_command: "python -m pytest",
    build_command: "",
    lint_command: "ruff check .",
    security_commands: ["bandit -q -r ."]
  }
];

export const tasks: Task[] = [
  {
    id: "task-checkout",
    repo_id: "checkout",
    title: "Checkout total is wrong when discount and tax are both applied.",
    description: "Discount must be applied before tax with a regression test.",
    status: "awaiting_approval",
    priority: "high",
    created_at: "2026-06-14T00:00:00Z",
    updated_at: "2026-06-14T00:10:00Z"
  }
];

export const traceSteps = [
  ["issue_intake", "completed", "Acceptance criteria extracted"],
  ["repo_scan", "completed", "TypeScript checkout repo, npm test"],
  ["relevance_ranking", "completed", "Selected src/checkout.ts and src/checkout.test.ts"],
  ["test_writer", "completed", "Added discount-before-tax regression"],
  ["patch_generation", "completed", "Generated small unified diff"],
  ["test_run", "completed", "Targeted and full tests passed"],
  ["security_scan", "completed", "No secret findings"],
  ["code_review", "completed", "Needs human review before approval"]
];

export const diff = `diff --git a/src/checkout.ts b/src/checkout.ts
--- a/src/checkout.ts
+++ b/src/checkout.ts
@@ -8,6 +8,6 @@ export function calculateTotal(input: CheckoutInput): number {
-  const taxed = input.subtotal * (1 + input.taxPercent / 100);
-  const discounted = taxed * (1 - input.discountPercent / 100);
-  const shipping = input.express ? input.shipping * 2 : input.shipping;
+  const discountedSubtotal = input.subtotal * (1 - input.discountPercent / 100);
+  const discounted = discountedSubtotal * (1 + input.taxPercent / 100);
+  const shipping = input.shipping;
   return Math.round((discounted + shipping) * 100) / 100;
 }`;
