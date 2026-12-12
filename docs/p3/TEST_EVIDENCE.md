# P3 Test Evidence (source material for report section 4)

Everything below is reproducible: `pip install -r requirements.txt -r requirements-dev.txt`, then `pytest`.
The section 4 authors use these facts; the report text is theirs.

## Results (run Dec 10, 2026)

| Measure | Value |
|---|---|
| Test functions | 23 (T1 to T23) |
| Test cases (with parameter values) | 29 |
| Passing | 26 |
| Failing, marked as known defects (`xfail strict`) | 3: T3 (D1), T4 (D2), T23 (D3) |
| Flaky | None seen in 5 runs |
| Line coverage (agent.py, lms.py, server.py) | 73% (284 statements, 74 missed) |
| Branch coverage | 74 branches, 12 partially covered |
| Tests with no assertion | 0 of 23 |
| External services needed | None: Moodle and Claude are stubbed |

How it is run: `pytest` (config in `pytest.ini`); coverage with
`pytest --cov=agent --cov=lms --cov=server --cov-branch --cov-report=term`.

`xfail(strict=True)` means: the test states the correct behaviour, currently fails because of a known defect, and
turns into a failure the moment the defect is fixed, so the marker must then be removed.

## 4.1 What we judged risky

| What could go wrong | How bad | What we did |
|---|---|---|
| The student sees the wrong status: a missing or late assignment shown as fine, or the reverse | High: a missed deadline | Boundary tests on late and missing: T5, T6 |
| The agent reads or changes data beyond the student's own access | High: privacy (FERPA) and integrity | T1 (own user id only), T12 (no write tools), T13 (unknown tools refused), T14 (approval gate), T23 (no sign-in: **fails**, D3) |
| Moodle or Claude is down and the student gets invented data or nothing | Medium: wrong answer looks right | T7, T15, T18, T21 |
| Assignments in the wrong order, so the nearest deadline is not first | Medium | T3, T4: **both fail**, D1 and D2 |

## 4.2 Partitions and boundaries

| Input | Classes the specification distinguishes | Boundary values | Test, or NONE |
|---|---|---|---|
| Submission time vs due time (late) | on time (at or before due) · late (after due) | due − 1 s · due · due + 1 s | T5 (all three) |
| Due date vs now (missing) | not yet due · past due · no due date | due in 1 h · due 60 s ago · duedate 0 | T6 · exact "due = now" NONE |
| Submission status | submitted · new · draft | — | T2, T6 · draft NONE |
| Message length | empty · 1 to 4,000 characters · over 4,000 | 0 (blank) · 4,000 · 4,001 | T20 · T19 · T19 |
| Tool name requested by the model | one of the 7 read tools · anything else | — | T17 · T13 |
| Assignment due dates for ordering | all dated · some undated | — | T3 (fails) · T4 (fails) |
| Due within the next 7 days (FR-06) | inside 7 days · outside · exactly 7 days | 6 d 23 h · 7 d · 7 d 1 s | NONE: no 7-day filter exists in the code |
| Moodle reply | data · error object · network failure | — | T1, T2 · T7 · NONE |
| Caller identity | signed-in student · anonymous | — | NONE (no sign-in exists) · T23 (fails) |

## 4.3 Test inventory and oracle sources

| ID | What it exercises | Oracle: expected result | Source of that oracle | Result |
|---|---|---|---|---|
| T1 | Course list | Only the token user's enrolled courses; Moodle asked with that user's id | FR-02 | Pass |
| T2 | Submission status | Each assignment shows the student's own status | FR-04 | Pass |
| T3 | Assignment order | Ascending due date | FR-05 | **Fail: D1** |
| T4 | Undated assignments | Listed after dated ones | UC-02 alternate flow A2 | **Fail: D2** |
| T5 | Late at the due-time boundary | Late only if submitted after the due time | UC-02 step 2 | Pass (3 cases) |
| T6 | Missing classification | Past due and not submitted = missing; no due date never missing | FR-04, UC-02 step 2 | Pass (4 cases) |
| T7 | Moodle returns an error | Adapter raises; no data returned | FR-07, QAS-03 | Pass |
| T8 | Instructions shown | HTML reduced to text, scripts removed | UC-02 step 4 | Pass |
| T9 | Unknown page | Error, no substitute | UC-01 alternate flow A4 | Pass |
| T10 | Announcements | Only the news forum is read | ADR-03 | Pass |
| T11 | Moodle request format | Arrays sent as `name[0]=value` | Moodle web-service REST docs [R2] | Pass |
| T12 | Tool set | 7 tools, none can write | Section 1.2 scope, ADR-05 | Pass |
| T13 | Unknown tool | Refused before reaching the LMS | QR-03, ADR-05 | Pass |
| T14 | Approval gate | Declined tool does not run | Section 1.2 scope | Pass |
| T15 | LMS failure inside a tool | Returned to the model as an error | FR-07 | Pass |
| T16 | Long question | Reaches the model untruncated | FR-01 acceptance test | Pass |
| T17 | Tool loop | Tool result goes back; final answer returned | UC-02 steps 1-2, ADR-03 | Pass |
| T18 | Model refusal | Visible message to the student | FR-07 | Pass |
| T19 | Message length limit | 4,000 accepted, 4,001 rejected | Server design limit (`server.py`) | Pass (2 cases) |
| T20 | Blank message | Rejected with 400 | FR-01 | Pass |
| T21 | Claude unreachable | 502 with a clear message; failed turn not kept | FR-07, QAS-03 | Pass |
| T22 | Follow-up question | Same session keeps the history | UC-01 steps 3-6 | Pass |
| T23 | Anonymous caller | Denied with 401/403 | QR-03, QAS-02 | **Fail: D3** |

## 4.6 Candidate blind spots (pick one, say why)

- **The model's own judgement.** Every agent test replaces Claude with scripted replies, so nothing here checks
  that real answers are grounded in course material (FR-03, QR-04) or that Claude picks the right tool. A wrong but
  confident answer passes every test.
- **Load and timing.** One request at a time; S-01 measured p95 13.26 s with 20 users, but no test enforces QR-01.
- **Moodle's real behaviour.** All Moodle replies are hand-written stubs built from its documentation; a field
  renamed in a Moodle upgrade would pass the suite and break the live system.

## 4.7 Known defects

| ID | What is wrong | Effect on the student | Found by | Why it is still here |
|---|---|---|---|---|
| D1 | `list_my_assignments` keeps Moodle's order instead of sorting by due date (FR-05) | The nearest deadline may not be first | T3 | Found Dec 10; fix is a one-line sort, not yet merged |
| D2 | Undated assignments are not placed after dated ones (UC-02 A2) | An undated item can appear before urgent ones | T4 | Same fix as D1 |
| D3 | The chat API has no sign-in; anyone who reaches it sees the configured student's data (QR-03) | Privacy risk outside a test setup | T23 | LTI 1.3 not built (CH-10, R7) |
| D4 | No 7-day "due soon" filter exists (FR-06); the model reads dates itself | "Due this week" depends on the model's arithmetic | Traceability review (no test possible) | Not built |
| D5 | Answers do not cite their source page (UC-01 step 4) | Student cannot check where an answer came from | Traceability review | Not built |

## Coverage reading (for 4.5)

73% of statements in the three modules run under test, and every test asserts something (0 of 23 without an
assertion). The untested 27% is mostly the terminal chat loop (`agent.main`), the web page routes, and the Moodle
grade fallback. The numbers say the adapter and server logic is exercised; they say nothing about whether
Claude's answers are correct.
