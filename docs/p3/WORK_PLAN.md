# P3 Work Plan: Group 1, LMS AI Agent

**Due: Friday, Dec 11, 2026, 11:59 PM Central.** One PDF on Canvas (John uploads) plus the video link on its first page.
**Demo format: recorded video.** About 5 to 7 minutes on the project and the working demo, then about 2 minutes per member on their own contribution.

Same rules as P2, and they are 20 of the 100 points per person:
1. Write your section and commit it **from your own GitHub account** through a **pull request (PR)**.
2. **Review one teammate's PR** (review chain below).
3. Write **your own §8 paragraph** and your **§9 AI-use row**. Nobody else can write these for you.

## What already exists

- The working system: agent, Moodle adapter, Moodle in Docker with the CS101 course, chat bubble (see ONBOARDING.md).
- **The test suite** (`tests/`, run with `pytest`): 23 tests, 29 cases, 26 pass, 3 fail on purpose because they
  found real defects (D1, D2, D3), 73% line coverage, 0 tests without an assertion.
- **docs/p3/TEST_EVIDENCE.md**: every fact section 4 needs, including the inventory with oracle sources, partitions
  with NONE rows, the defect list and the coverage reading. Use it; write the report text yourself.

## Who does what

| Member | Report sections | Code / other | Reviews PR of |
|---|---|---|---|
| **John** | §0 Records (0.1, 0.2, 0.3, 0.4 changes since P2), §1 Executive summary, §7 Demonstration plan | Test suite (done); edits and uploads the video; assembles the PDF, tags `p3`, uploads to Canvas | Erik |
| **Erik** | §2 Final scope (2.1 delivered, 2.2 dropped or deferred) | Follows §3.1 on his own laptop from an empty folder and writes **Appendix B** (clean-clone transcript) | Ahmad |
| **Ahmad** | §3 The implemented system (3.1 clean clone, 3.2 component inventory, 3.3 deviations from P2) | **Fixes D1 and D2** in `lms.py` (sort by due date, undated last) and removes the two `xfail` markers so T3 and T4 pass | Zaid |
| **Zaid** | §4.1 to §4.4 (what we tested and why, partitions, inventory with oracles, results) | Re-runs `pytest` after Ahmad's fix and updates the numbers | Daniel |
| **Daniel** | §5 Traceability (5.1 matrix with code line and test, 5.2 gap analysis), §6 Limitations | Appendix C (repository map) | Omor |
| **Omor** | §4.5 Two numbers, §4.6 What the suite cannot catch, §4.7 Known defects | (Backup if Omor is unavailable: Zaid) | John |
| **Everyone** | Your own §8 entry and §9 row | Join the video recording session (Friday 6 PM) | |

## Timeline (Friday, Dec 11)

| When | Done when |
|---|---|
| **11 AM** | Everyone has pulled `main` and can run `pytest`. Ahmad's D1/D2 fix PR is open |
| **3 PM** | Every section PR is open. Erik has run the clean clone (Appendix B) |
| **5 PM** | Every PR is reviewed and merged |
| **6 PM** | **Everyone together on one call:** record the 5 to 7 minute demo, then each member's 2-minute segment |
| **8 PM** | Video uploaded to UT Dallas Box or OneDrive; link shared with the instructor |
| **10 PM** | John assembles the PDF (video link on page 1), commits it to `/docs/p3`, tags `p3` |
| **11 PM** | John uploads the PDF to Canvas. One upload only |

## The video (about 5 to 7 minutes, then about 2 minutes per member)

Recorded **together, in one session, on Friday at 6 PM** (one call, John shares his screen and records). The
report sections are done asynchronously before then; come to the session with your section merged and your
2-minute segment thought through.

**Scenario (one, end to end):** a student opens the CS101 course in Moodle, clicks the chat bubble and asks
**"Am I missing anything?"**. The agent reads Moodle with the student's token and answers that Reading
Reflection 1 is missing and the Python Basics Check was late, then explains the late policy from the syllabus.

| Part | Time | Content | Who |
|---|---|---|---|
| 1 Title | 10 s | LMS AI Agent, Group 1, section .010, all six names, one sentence on what it does | John |
| 2 Problem | 30 s | One student who checks three courses to find what is due | Erik |
| 3 What we built | 30 s | In: read-only study assistant in Moodle. Not in: sign-in per student, source citations, 7-day filter | Erik |
| 4 System picture | 45 s | Component view, pointing at chat bubble → server → agent → Moodle adapter → Moodle, and Claude | Ahmad |
| 5 **Live scenario** | 2½–3 min | Run it from a fresh clone with the data seeded (say so). No cuts in the middle | John (screen) + Ahmad (narration) |
| 6 Testing | 45 s | What was risky; 73% coverage and 0 tests without an assertion; T3 found D1 | Zaid |
| 7 Traceability | 30 s | Walk FR-04 (what we just saw): requirement → `lms.py` → T2/T6 → OK; plus FR-05 (D1) and QR-03 (D3) | Daniel |
| 8 Limitations | 30 s | p95 13.26 s vs 5 s (S-01), no per-student sign-in (D3), no source citations (D5) | Daniel |
| 9 Members | ~2 min each | Each person, in their own voice: what they produced, where to see it, one thing they got wrong and fixed | All six |

Recording rules from the clinic slides: large fonts, notifications off, unrelated tabs closed, **no API keys or
passwords on screen** (do not open `.env`), seed the data first and say so, and if a step fails, show it and say
what went wrong rather than hiding it.
