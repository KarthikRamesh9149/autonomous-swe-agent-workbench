# Agent Workflow

1. Issue intake normalizes the task and acceptance criteria.
2. Repository scan detects language, framework, commands, and files.
3. Relevance ranking selects candidate files using OpenAI or mock mode.
4. Bug reproduction records the expected failing behavior.
5. Test writing creates a targeted regression plan.
6. Implementation planning captures root cause, steps, risks, and rollback.
7. Patch generation creates a unified diff.
8. Patch application validates paths and applies through the backend service.
9. Test runner executes allowlisted commands in the repository.
10. Repair loops analyze failures and retry within a configured limit.
11. Security scanning checks for secrets and local security findings.
12. PR summary and AI review are generated.
13. Human approval is required for approve, reject, or request changes.

No private chain-of-thought is stored. The UI shows product-level summaries.
