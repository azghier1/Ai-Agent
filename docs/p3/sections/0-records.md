# 0 Records

## 0.1 Revision history

| Version | Date | Author | Summary of change |
|---|---|---|---|
| 1.0 | Nov 8, 2026 | John Bramlet (assembly), all members | P2 baseline: analysis and high-level design (tag `p2`) |
| 1.1 | Dec 10, 2026 | John Bramlet | Test suite T1 to T23, test evidence, P3 work plan |
| 1.2 | Dec 11, 2026 | All members | Sections 2 to 6 and 8 to 9 added through pull requests (see 0.2) |
| 2.0 | Dec 11, 2026 | John Bramlet | P3 final: report assembled, video linked on the cover, tag `p3` |

## 0.2 Individual contribution record for P3

| Team member | What this person produced for P3 (sections and files) | Evidence | Verifiable at |
|---|---|---|---|
| John Bramlet | Test suite T1 to T23 in `/tests/` (risk-based, every oracle cites a requirement, use-case step or ADR; found defects D1 to D3); `docs/p3/TEST_EVIDENCE.md`; `docs/p3/WORK_PLAN.md`; sections 0, 1 and 7; the P3 PDF build script and its final-mode checks; integrating teammates' merged sections; the demo recording and the assembled video | PR #13 (commit `554a9dd`, reviewed by Zaid) and PR #14 (commits `ef7c740`, `db02ed7`, `da7055a`, `9cd9632`, review by Zaid); integration commits `826e1ca`, `b89ad06`, `c86ee77`; reviewed Erik's PR #16 | github.com/azghier1/Ai-Agent |
| Erik Sandoval | Section 2 (final scope and deferred requirements); Appendix B (clean-clone evidence); his section 8 and 9 entry | PR #16 (commits `3f5e456`, `389b3e5`, `026d7f6`, reviewed by John); reviewed Ahmad's PR #17 | github.com/azghier1/Ai-Agent |
| Ahmad Zghier | Fix for defects D1 and D2 in `lms.py` (FR-05 ordering) and enabling tests T3 and T4; section 3 (implemented system and clean-clone instructions); his section 9 row; his section 8 entry was transcribed from his own recorded segment by John (`b89ad06`) | PR #17 (commits `307584a`, `89180f5`, `a8d2997`, `2808e78`, `8854fef`, reviewed by Erik); reviewed Zaid's PR #15 | github.com/azghier1/Ai-Agent |
| Zaid Abusamra | Sections 4.1 to 4.4 (risk-based testing, partitions, results); his section 8 and 9 entry | PR #15 (commits `df288fc`, `529ebad`, reviewed by Ahmad); reviewed John's PRs #13 and #14 and Daniel's PR #18 | github.com/azghier1/Ai-Agent |
| Daniel Habib | Section 5 (traceability matrix FR-01 to FR-08, QR-01 to QR-04, CON-01, CON-02 and gap analysis); section 6 (limitations, risks, next steps); Appendix C (repository map); his section 8 and 9 entry | PR #18 (commits `d36c641`, `aae24eb`, `170510d`, `471408b`, `5b4b3ac`, `11b991a`, `3e6556e`, `c06cdfa`, `464c5bf`, reviewed by Zaid); reviewed Omor's PR #19 (`750b3af`, `9431e6c`) | github.com/azghier1/Ai-Agent |
| Omor Igiehon | Sections 4.5 to 4.7 (the two quality numbers, what the tests cannot catch, known defects); his section 8 and 9 entry | PR #19 (commits `7adaa99`, `4ca2f14`, review by Daniel); file placement and heading fixes made by John after that review, in `826e1ca` | github.com/azghier1/Ai-Agent |

## 0.3 Where our evidence lives

| | |
|---|---|
| Repository URL (code, tests, diagram sources) | https://github.com/azghier1/Ai-Agent |
| Access: public, or instructor has read access? | Public |
| Document collaboration platform, if not Git | None: every section is a Markdown file in `docs/p3/sections/`, committed by its author through a pull request |
| Appendix A supplied? | Not required (the document was written in Git) |

## 0.4 Changes since P2

P2 scored 44/48 for the team. The feedback named four assembly problems; each has a row below.

| P2 feedback or finding | What we changed | Where to see it |
|---|---|---|
| Section 9.2 said no S-01 results were available while section 8 reported them in full: two sections of one baseline contradicted each other | Sections that depend on others (traceability, testing, limitations) are written from `main` after the sections they cite are merged, and every figure in the report (p50 8.59 s, p95 13.26 s, 0/100 within 5 s, test counts, coverage) comes from one source file, `docs/p3/TEST_EVIDENCE.md` or `spikes/S-01-latency/summary.txt` | §2.1, §4.4, §5.1, §6 |
| The 9.1 preamble said it was written against unmerged branches, with object names it admitted were not yet reconciled | The P3 matrix in §5.1 names only files, lines and tests that exist on `main` at the `p3` tag; the review of each section PR checks the names against the code | §5.1; PR reviews listed in 0.2 |
| An internal note to the team, asking for a spelling check before assembly, was left in 6.5 | The P3 build (`docs/p3/build_pdf.py --final`) refuses to produce the PDF while a section, a member's entry or the video link is missing or a placeholder remains, and the assembler reads the full PDF before it is tagged | `docs/p3/build_pdf.py`; this PDF |
| QAS-01 kept the 5.0 s target that our own spike S-01 disproved, with no change request raised | Change raised: QR-01 / QAS-01 stays as the requirement, and is now recorded as **not met** with the S-01 evidence instead of being carried silently. Changing the measure (for example, time to the first visible words) is listed as the first next step rather than lowering the number to fit the result | §2.1 (QR-01: No), §2.2, §5.1 (QR-01: PARTIAL, with S-01 showing the target is not met), §6 |
