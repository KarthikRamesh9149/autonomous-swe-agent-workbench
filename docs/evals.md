# Evals

Eval cases live in `evals/tasks/*.json` and define the repo, issue, expected files, commands, success criteria, forbidden changes, security requirements, patch limits, and repair-loop limits.

Metrics include issue resolution rate, test pass rate, regression failure rate, security pass rate, patch quality score, cost score, latency score, and repair loops.

`make evals` runs the mock eval suite. CI runs mock evals only, so OpenAI credentials are not required.
