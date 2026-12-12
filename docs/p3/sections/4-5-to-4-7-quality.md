## 4.5 Two numbers, not one

| Measure | Value | What it does and does not tell a reader |
|---|---|---|
| Statement or line coverage | 73% total in the coverage report (`agent.py`, `lms.py`, `server.py`, branch measurement on). 210 of 284 statements run; 74 missed. | Tells a reader that the Moodle adapter and the server logic are exercised by the tests. Does not tell a reader that the lines that ran were checked correctly. The untested remainder is mostly the terminal chat loop (`agent.main`), the web page routes, and the Moodle grade fallback. |
| Branch coverage (if available) | 74 branches, 12 partially covered | Tells a reader that most decision points were taken in at least one direction. Does not tell a reader that the outcome at each branch was verified, or that the 12 partial branches are the safe ones. |
| Mutation score, or tests with no assertion | Mutation analysis not run. 0 of 23 test functions have no assertion, and 0 assert only that nothing threw. | Tells a reader that every test checks something. Does not tell a reader that those checks are strong enough to fail when the code is wrong, since no mutation score exists to show it. |
| **Our one-sentence reading of the pair** | | About three quarters of our code runs under test and every test asserts a value taken from a requirement or design record, so the adapter and server logic are checked; but both numbers describe our code, not Claude's answers, so they say nothing about whether the answers a student receives are correct or grounded in course material. |

## 4.6 What this suite cannot catch

The suite cannot catch a wrong or ungrounded answer from the model itself. The agent-loop tests T16 to T18 replace Claude with scripted replies, and the server tests T19 to T23 replace the agent call entirely, so the tests check how our code handles a tool call or a refusal, but never whether the real model picks the right tool, reads the result correctly, or bases its answer on course material (FR-03, QR-04). A confident wrong answer would pass every test we have. This matters most for "due this week" questions: the 7-day filter in FR-06 was not built (see D4 and the NONE row in §4.2), so the model does the date arithmetic itself, and no test can check that arithmetic without a live model. Catching this class of defect would need a set of graded questions run against the real model and a human reading the answers; no such evaluation exists yet, which is why QR-04 is not demonstrated.

## 4.7 Known defects and limitations

| ID | What is wrong | Effect on the user | Why it is still here |
|---|---|---|---|
| D1 | `list_my_assignments` keeps Moodle's order instead of sorting by due date (FR-05). Found by T3. | The nearest deadline may not be listed first. | Fixed in PR #17: assignments are now sorted by due date, and T3 passes. |
| D2 | Undated assignments are not placed after dated ones (UC-02 alternate flow A2). Found by T4. | An undated item can appear before urgent ones. | Fixed in PR #17 with D1: undated assignments are listed last, and T4 passes. |
| D3 | The chat API has no sign-in, so anyone who can reach it sees the configured student's data (QR-03). Found by T23. | Privacy risk (FERPA) outside a test setup. | LTI 1.3 sign-in was not built (CH-10, R7). |
| D4 | No 7-day "due soon" filter exists (FR-06); the model reads the dates itself. Found by traceability review; no test is possible. | "Due this week" answers depend on the model's date arithmetic. | Not built. |
| D5 | Answers do not cite their source page (UC-01 step 4). Found by traceability review. | A student cannot check where an answer came from. | Not built. |
