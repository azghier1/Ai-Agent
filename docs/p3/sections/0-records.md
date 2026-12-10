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
| John Bramlet | Test suite T1 to T23 in `/tests/` (risk-based, every oracle cites a requirement, use-case step or ADR; found defects D1 to D3); `docs/p3/TEST_EVIDENCE.md`; `docs/p3/WORK_PLAN.md`; sections 0, 1 and 7; the P3 PDF build script; video script and recording | Commits `554a9dd`, `a0cac64`, `7ee5b5f`; the section commits in this branch | github.com/azghier1/Ai-Agent |
| Erik Sandoval | | | github.com/azghier1/Ai-Agent |
| Ahmad Zghier | | | github.com/azghier1/Ai-Agent |
| Zaid Abusamra | | | github.com/azghier1/Ai-Agent |
| Daniel Habib | | | github.com/azghier1/Ai-Agent |
| Omor Igiehon | | | github.com/azghier1/Ai-Agent |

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
| The 9.1 preamble said it was written against unmerged branches, with object names that "still need reconciliation" | The P3 matrix in §5.1 names only files, lines and tests that exist on `main` at the `p3` tag; the review of each section PR checks the names against the code | §5.1; PR reviews listed in 0.2 |
| An internal note to the team was left in 6.5 ("...should be checked for exact spelling before the team assembles its PDF") | The P3 build (`docs/p3/build_pdf.py --final`) refuses to produce the PDF while a section, a member's entry or the video link is missing or a placeholder remains, and the assembler reads the full PDF before it is tagged | `docs/p3/build_pdf.py`; this PDF |
| QAS-01 kept the 5.0 s target that our own spike S-01 disproved, with no change request raised | Change raised: QR-01 / QAS-01 stays as the requirement, and is now recorded as **not met** with the S-01 evidence instead of being carried silently. Changing the measure (for example, time to the first visible words) is listed as the first next step rather than lowering the number to fit the result | §2.1 (QR-01: No), §2.2, §5.1 (QR-01: NOT IMPLEMENTED / NO EVIDENCE of meeting it), §6 |
