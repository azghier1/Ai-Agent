# 4 Testing and Evaluation

## 4.1 What was tested and why

The testing strategy prioritizes failures that could mislead a student about coursework or expose course records. The suite exercises the Moodle adapter (`lms.py`), the tool-calling loop (`agent.py`) and the HTTP chat interface (`server.py`). It uses controlled Moodle responses, scripted Claude responses and an in-process FastAPI test client. It therefore checks application behavior against known inputs without a running Moodle server, a real API key or paid model requests.

| Risk | Why it matters | Test approach and evidence |
|---|---|---|
| Incorrect submission status, late flag or missing flag | A student could overlook work or incorrectly believe a deadline was missed. | T2 checks each assignment's status; T5 tests submission times immediately before, at and after the deadline; T6 covers overdue, future, submitted and undated work. |
| Access beyond the configured student's records or an unintended write | Course records require access control, and the agreed assistant scope is read-only. | T1 checks the token user's ID in the enrollment request; T12 checks the seven declared tool names; T13 rejects an unknown tool; T14 exercises a declined approval gate; T23 tests anonymous access and exposes D3. These do not establish full multi-student authorization. |
| A nearest deadline hidden by incorrect ordering | Students need dated assignments first, in chronological order. | T3 deliberately supplies dates out of order; T4 places an undated item first. Their strict expected failures identify D1 and D2 in the tested version. |
| A service failure presented as valid data, or a failed request retained in history | A plausible but unsupported answer can mislead the student; retained failed turns can corrupt follow-ups. | T7 and T15 test adapter/tool error propagation; T18 checks a scripted refusal; T21 simulates a Claude connection failure and verifies HTTP 502, a message and history rollback. T22 checks session-history retention for successful turns. |
| Input truncation or incorrect request handling | Questions and retrieval results must reach the intended layer without silent alteration. | T8–T11 check content normalization and Moodle lookup/parameter behavior; T16 checks long text at the agent boundary; T17 checks the scripted tool loop; T19–T20 check server input limits. |

This is an automated unit/component suite, not a live end-to-end demonstration. A passing stubbed test is evidence for its specific assertion, rather than proof that all acceptance criteria for the linked requirement have been met. In particular, T1 does not authenticate the browser caller, T12 checks tool declarations rather than every possible side effect, and T14 applies the approval gate to an existing read tool for the test; it does not introduce an implemented write workflow.

## 4.2 Input partitions and boundaries

The table preserves untested partitions as **NONE**. Their absence is a coverage gap, not a passing result. Conditions and test references were checked against the actual test bodies, including the parameterized cases.

| Input or condition | Partitions | Boundary values / representative inputs | Test coverage or NONE |
|---|---|---|---|
| Submission time relative to deadline | On time (at or before deadline); late (after deadline) | Due time − 1 second; exactly due time; due time + 1 second | T5: all three cases. |
| Due date relative to current time | Future; past; no date; exactly now | Now + 3,600 seconds; now − 60 seconds; Moodle `duedate=0`; due time exactly equal to now | T6 covers future, past and no date. **NONE** for exact due = now. The T6 zero-offset case sets an absent date; it is not an equality-to-now test. |
| Submission status | Submitted; new/unsubmitted; draft | `submitted`, `new`, `draft` | T2/T6 cover submitted and new. **NONE** for draft. |
| Chat message length | Blank; valid nonblank input; over limit | Three spaces; 0 characters; 1 character; 4,000 characters; 4,001 characters | T20 covers whitespace-only blank input; T19 covers 4,000 and 4,001. **NONE** for exactly 0 and exactly 1 character through the HTTP endpoint. Other valid lengths occur in T21/T22. |
| Tool requested by model | Declared read tool; unknown tool | `list_my_assignments`; `delete_everything` | T17 covers a declared tool; T13 covers an unknown tool. T12 checks that seven tool names are declared and contain none of the tested write words. |
| Approval decision | Approval required and declined; approval not required | Declined callback; ordinary retrieval | T14 covers declined approval; T17 covers ordinary retrieval. **NONE** for an approval-required tool with an affirmative callback. |
| Assignment ordering | All assignments dated; a mixture of dated and undated | Dates +9, +1 and +5 days; an undated item followed by a dated item | T3 and T4 respectively; both expose known defects in this version. **NONE** for tied dates or an empty ordering fixture. |
| Due within seven days (FR-06) | Inside; exactly at boundary; outside | 6 days 23 hours; 7 days; 7 days 1 second | **NONE**: no dedicated seven-day filter is implemented. Existing missing/late tests do not test this requirement. |
| Moodle response | Normal data; Moodle error object; transport/network failure | Stubbed course/assignment records; `exception`/`message`; connection failure | T1/T2 cover data; T7 covers an error object. **NONE** for Moodle network failure. T21 concerns Claude, not Moodle. |
| Caller identity | Authenticated student; anonymous caller | Verified identity; request without credentials | **NONE** for authenticated per-student access because sign-in is absent. T23 exercises the anonymous partition and exposes D3. |

T16 calls `agent.ask` directly with roughly 4,500 characters, while T19 tests the server's 4,000-character limit. These assertions concern different layers and do not imply that the HTTP API accepts a 4,500-character message.

## 4.3 Test inventory and expected-result sources

An oracle is the expected result against which an assertion is checked. Requirement, use-case and ADR identifiers below refer to the P2 baseline files: [requirements](../../p2/sections/3-requirements.md), [expanded use cases](../../p2/sections/4-use-cases.md), [QAS definitions](../../p2/sections/6-design.md), [ADRs](../../p2/sections/7-rationale.md) and [scope](../../p2/sections/1-introduction.md). Exact implementation details, such as an HTTP status or parameter encoding, are identified as design/adapter rules rather than requirements that explicitly prescribe them. Test IDs match the `test_Tn_...` function names.

| ID | Test file / behavior checked | Expected result (oracle) | Source and scope of the expectation | Result at tested revision |
|---|---|---|---|---|
| T1 | `test_lms_moodle.py`: enrolled courses | Normalized course list matches the stub; enrollment lookup uses token user ID 42. | FR-02; verifies the adapter's user-ID request, not browser authentication or a real enrollment database. | Pass |
| T2 | `test_lms_moodle.py`: per-assignment status | Lab reports `submitted`; Quiz reports `new`. | FR-04: retrieve the student's assignment/submission status. | Pass |
| T3 | `test_lms_moodle.py`: due-date order | Early, middle, late, regardless of Moodle's input order. | FR-05: ascending due date. | XFAIL — D1 |
| T4 | `test_lms_moodle.py`: undated item | Dated assignment appears before the undated assignment. | UC-02 alternate flow A2: undated work follows dated work. | XFAIL — D2 |
| T5 | `test_lms_moodle.py`: late boundary | Late is false at −1 and 0 seconds, true at +1 second relative to the deadline. | UC-02 step 2 status presentation; the adapter's strict “submitted after due time” rule supplies the exact boundary. | Pass — 3 cases |
| T6 | `test_lms_moodle.py`: missing classification | Past-due new work is missing; future, submitted or undated work is not missing. | FR-04 and UC-02 step 2, refined by the adapter's missing-status rule. | Pass — 4 cases |
| T7 | `test_lms_moodle.py`: Moodle error object | `RuntimeError` with the Moodle error message, rather than returned course data. | FR-07 / QAS-03 failure handling; raising is the adapter-level rule. Does not test the visible notice or QAS timing target. | Pass |
| T8 | `test_lms_moodle.py`: assignment HTML | Readable instructions equal `Write a loop`, `a`, `b` on separate lines; script content removed. | UC-02 step 4 instruction display; `html_to_text` supplies the normalization rule. | Pass |
| T9 | `test_lms_moodle.py`: unknown page | `ValueError` identifying page 99; no substitute page returned. | UC-01 alternate flow A4's unavailable-source behavior, checked only at adapter level. | Pass |
| T10 | `test_lms_moodle.py`: announcements | Returned announcement comes from news forum 4, not general forum 1. | ADR-03 read-only/on-demand retrieval; `MoodleLMS.list_announcements` supplies the news-forum mapping. | Pass |
| T11 | `test_lms_moodle.py`: REST parameters | Lists/nested options become bracketed keys and boolean true becomes 1. | Moodle REST format, baseline reference R2; `_flatten` implements the encoding rule. | Pass |
| T12 | `test_agent.py`: declared tools | Exactly seven tool names and none contain the tested write-action words. | Section 1.2 read-only scope and ADR-05's restricted-access design. This is a declaration check, not exhaustive authorization testing. | Pass |
| T13 | `test_agent.py`: unknown tool | Error `Unknown tool delete_everything`; the spy LMS method is not called. | ADR-05 restricted access; QR-03's security goal supports this guard but is not fully verified by it. | Pass |
| T14 | `test_agent.py`: declined approval | An approval-required tool is refused with an error result mentioning the decline. | Read-only scope / approval design in `agent.run_tool`; the test temporarily marks a read tool as requiring approval. | Pass |
| T15 | `test_agent.py`: LMS tool error | Error result begins `Error:` and includes the unknown course ID. | FR-07; verifies error propagation to the model, not the real model's user-facing response. | Pass |
| T16 | `test_agent.py`: long question | Scripted model receives the full question unchanged. | FR-01 no-truncation intent; one direct-agent example, not the complete ten-question acceptance exercise. | Pass |
| T17 | `test_agent.py`: tool loop | Assignment result is sent back without an error, contains the missing reflection, and the scripted final answer is returned. | UC-02 steps 1–2 and ADR-03's on-demand tool flow. Does not verify real Claude reasoning. | Pass |
| T18 | `test_agent.py`: model refusal | Returned reply contains a visible refusal message. | `agent.ask` refusal-handling design; related to FR-07's understandable-failure goal, although FR-07 specifically concerns LMS retrieval. | Pass |
| T19 | `test_server.py`: length boundary | HTTP 200 for 4,000 characters; HTTP 400 for 4,001. | `server.py` message-length design limit; FR-01 provides the broader input goal. | Pass — 2 cases |
| T20 | `test_server.py`: blank message | Whitespace-only message produces HTTP 400. | `server.py` blank-input validation; FR-01's question-input goal. | Pass |
| T21 | `test_server.py`: Claude outage | HTTP 502 and explanatory detail; failed turn leaves no messages in session history. | FR-07 / QAS-03 failure-handling intent, extended to model failure by server design. No timed 20-outage QAS acceptance run. | Pass |
| T22 | `test_server.py`: follow-up history | Second request with the same session ID retains `hi` followed by `again`. | UC-01 steps 3–6 conversation continuity; checks server history rather than actual model follow-up quality or citations. | Pass |
| T23 | `test_server.py`: anonymous access | Unauthenticated chat request returns HTTP 401 or 403. | QR-03 / QAS-02; this single negative case exposes a failure, not the complete 20-attempt authorization acceptance set. | XFAIL — D3 |

The 23 functions collect as 29 cases: T5 contributes three cases, T6 four and T19 two; each other function contributes one. An XFAIL records a failed assertion for a known defect and is not counted as a passing behavior.

## 4.4 Execution results and defects found

Execution evidence and the exact run environment are recorded with this report. The tested source is the P3 suite branch, whose PR was pending at the time of this check; its production modules match the `main` baseline inspected at the start of the run. No production behavior or `xfail` marker is changed by this documentation contribution.

**Run identification.** The suite was executed on December 10, 2026, on Windows with Python 3.12.14, against [`tests/p3-suite` commit `7ee5b5f82d3929eb4d259a0f51735b1b66df9b5c`](https://github.com/azghier1/Ai-Agent/tree/7ee5b5f82d3929eb4d259a0f51735b1b66df9b5c). Its production files match `main` commit `73f1525`; the suite itself is supplied by PR #13 and was not yet on `main` at this check. The reference material is [TEST_EVIDENCE.md at that same revision](https://github.com/azghier1/Ai-Agent/blob/7ee5b5f82d3929eb4d259a0f51735b1b66df9b5c/docs/p3/TEST_EVIDENCE.md). Dependencies were installed from both requirements files into an isolated environment; the exact resolved versions are retained with the run.

| Measure | Observed result |
|---|---|
| Named test functions / IDs | 23, T1–T23 |
| Collected cases after parameterization | 29 |
| Passing cases | 26 |
| Known failing cases reported as XFAIL | 3: T3/D1, T4/D2, T23/D3 |
| Unexpected failures / collection or execution errors | 0 / 0 |
| Normal pytest exit status | 0, with strict expected failures still present |
| External services exercised | None; Moodle and Claude are stubbed |

The recorded output is `26 passed, 3 xfailed`. Pytest's successful exit status means the suite behaved as configured, not that all product requirements passed. The three tests marked `xfail(strict=True)` still assert the desired behavior. Their assertions fail because the implementation has the documented defects; an unexpected pass would make the strict-marker run fail until the obsolete marker is removed.

| Defect demonstrated by execution | Evidence | Result and consequence |
|---|---|---|
| D1: assignments retain Moodle order rather than ascending due date | T3; diagnostic replay with `--runxfail` | Actual first item is “Late one” instead of “Early one”; FR-05 is not met by this method. |
| D2: undated assignments can precede dated ones | T4; diagnostic replay with `--runxfail` | Actual order is “No date”, “Dated”, contradicting UC-02 A2. |
| D3: anonymous chat access is accepted | T23; diagnostic replay with `--runxfail` | Actual HTTP status is 200 rather than required 401/403, exposing the missing identity boundary. The test uses a stubbed reply; it does not itself retrieve real student records. |

A separate diagnostic replay of only T3, T4 and T23 with `--runxfail` produced three ordinary assertion failures and exit status 1, confirming the reasons behind the XFAIL results. This diagnostic outcome is intentional and separate from the normal 29-case run. D4 (no dedicated seven-day filter) and D5 (missing source citations) remain review-identified implementation gaps, rather than extra failing cases in this suite. The complete known-defect list and test-quality discussion belong to Sections 4.5–4.7.

**Reproduction.** From the repository root containing the test suite, use the following commands. Before PR #13 merges, the recorded source is available on `tests/p3-suite`; after it merges, use the current `main` and record the new commit when rerunning.

```powershell
python -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt -r requirements-dev.txt
.\.venv\Scripts\python.exe -m pytest
```

The normal run was captured with `python -m pytest -ra --junitxml=pytest.xml`; `-ra` adds outcome details and the XML option records cases without changing their assertions. `tests/conftest.py` sets a deliberately fake Claude key and an empty Moodle token; no real credentials or running services are required. Plain `pytest` uses the same `pytest.ini` test selection and quiet-output configuration.

**Evidence files.** The committed [execution log](../evidence/zaid-2026-12-10/pytest.txt), [JUnit case report](../evidence/zaid-2026-12-10/pytest.xml), [known-defect replay](../evidence/zaid-2026-12-10/known-defects.txt), [resolved dependency versions](../evidence/zaid-2026-12-10/requirements-resolved.txt) and [run metadata](../evidence/zaid-2026-12-10/run-metadata.json) make the result attributable to an exact source and environment. They are offline test evidence, not a clean-clone demo transcript, model-accuracy evaluation, live-Moodle integration run or new latency benchmark.

At this snapshot, Ahmad's D1/D2 repair is not available on `main` or the tested suite branch. The expected post-fix outcome of 28 passed and 1 xfailed is therefore **not a measured result of this report**. Once the repair and removal of T3/T4's strict markers merge, the suite must be rerun at that new commit and this result table, inventory statuses and evidence refreshed. D3 remains open unless identity checks are implemented and verified.
