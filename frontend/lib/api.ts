export type Repository = {
  id: string;
  name: string;
  path: string;
  language: string;
  framework: string;
  test_command: string;
  build_command: string;
  lint_command: string;
  security_commands: string[];
};

export type Task = {
  id: string;
  repo_id: string;
  title: string;
  description: string;
  status: string;
  priority: string;
  created_at: string;
  updated_at: string;
};

const API_BASE = process.env.NEXT_PUBLIC_API_BASE_URL ?? "http://localhost:8000";

export async function api<T>(path: string, token?: string, init: RequestInit = {}): Promise<T> {
  const response = await fetch(`${API_BASE}${path}`, {
    ...init,
    headers: {
      "Content-Type": "application/json",
      ...(token ? { Authorization: `Bearer ${token}` } : {}),
      ...(init.headers ?? {})
    },
    cache: "no-store"
  });
  if (!response.ok) {
    throw new Error(`${response.status} ${response.statusText}`);
  }
  return response.json() as Promise<T>;
}

export const demoToken =
  typeof window !== "undefined" ? window.localStorage.getItem("workbench_token") ?? "" : "";
