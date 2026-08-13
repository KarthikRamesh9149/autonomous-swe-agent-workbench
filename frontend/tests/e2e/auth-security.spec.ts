import { expect, test } from "@playwright/test";

test("login uses a protected cookie and never browser storage", async ({ page, context }) => {
  await page.goto("/login");
  await expect(page.getByLabel("Email")).toHaveValue("");
  await expect(page.getByLabel("Password")).toHaveValue("");
  await page.getByLabel("Email").fill("engineer@example.com");
  await page.getByLabel("Password").fill("e2e-only-password");
  await page.getByRole("button", { name: "Sign in" }).click();
  await expect(page).toHaveURL(/\/dashboard$/);

  const session = (await context.cookies()).find((cookie) => cookie.name === "workbench_session");
  expect(session?.httpOnly).toBe(true);
  expect(session?.sameSite).toBe("Strict");
  expect(await page.evaluate(() => localStorage.getItem("workbench_token"))).toBeNull();
});

test("invalid credentials do not create a session", async ({ page, context }) => {
  await page.goto("/login");
  await page.getByLabel("Email").fill("admin@example.com");
  await page.getByLabel("Password").fill("not-the-password");
  await page.getByRole("button", { name: "Sign in" }).click();
  await expect(page.getByText("Sign-in failed. Check your credentials and try again.")).toBeVisible();
  expect((await context.cookies()).some((cookie) => cookie.name === "workbench_session")).toBe(false);
});
