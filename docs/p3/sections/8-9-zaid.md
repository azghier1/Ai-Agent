## 8 Zaid Abusamra

For P3, I produced Sections 4.1–4.4: testing risks, partitions and boundaries, the T1–T23 inventory with expected-result sources, and execution results. My report is in `docs/p3/sections/4-1-to-4-4-testing.md`, with evidence in `docs/p3/evidence/zaid-2026-12-10/`, committed in `df288fc` through PR #15. I reran the suite and used Codex to help check the results: 26 passed and three expected failures across 29 cases. One thing I got wrong was thinking T6's zero case tested a deadline equal to “now.” Checking the test body with Codex showed that zero means no due date, so I recorded the exact-now boundary as NONE rather than claiming it was tested. The saved logs, dependency versions, source commit and run metadata support the reported results.

## 9

| Member | Tool | What it was used for | How the output was verified |
|---|---|---|---|
| Zaid Abusamra | Codex, OpenAI | Help inspecting test code, drafting the testing report and contribution statement, running additional checks, and organizing evidence. | I used Codex to compare the report with TEST_EVIDENCE.md, the test bodies and execution logs. The checks confirmed 23 test functions, 29 cases, 26 passes, three expected failures and untested boundaries. Supporting logs and run metadata are included in PR #15. |
