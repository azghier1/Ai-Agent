## 8 Omor Igiehon

I wrote §4.5 (coverage and oracle-strength measures), §4.6 (what the suite cannot catch) and §4.7 (known defects D1–D5) of this report, working from our test results of Dec 10 (`TEST_EVIDENCE.md`, `pytest` run, 23 test functions, 3 `xfail` defects). This can be verified in docs/p3/sections/4-5-to-4-7-quality.md, pull request #19 (commits 7adaa99 and 4ca2f14). One thing I got wrong: in my P2 submission for the domain model, I did not account for the defects that would be taking place and how they would affect the classes as a whole.

## 9

| Omor Igiehon | Claude (configured as `claude-sonnet-5-5`), Dec 11, 2026 | Double-checked my original drafts of §4.5, §4.6 and §4.7 from our `TEST_EVIDENCE.md` to ensure I did not miss any information. It also read the project repository. | The statement counts in my drafts were rechecked against the evidence file (210 of 284 run, which is 73.9%, against the 73% in the coverage report), and every test ID in the drafts were matched to the §4.3 inventory. Claude did not run the tests or re-run any coverage numbers, so the figures are as reported in our evidence file. |
