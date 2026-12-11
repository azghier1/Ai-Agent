# Zaid's Sections 4.1–4.4 execution evidence

Source tested: `tests/p3-suite` at `7ee5b5f82d3929eb4d259a0f51735b1b66df9b5c`, on December 10, 2026 (Central date). No production files or test markers were edited. The report is `docs/p3/sections/4-1-to-4-4-testing.md`.

- `pytest.txt`: normal 29-case run; 26 passed, 3 xfailed, exit 0.
- `pytest.xml`: machine-readable case output. Pytest serializes expected failures as `<skipped type="pytest.xfail">`; these three records are known assertion failures, not three ordinary unexecuted tests.
- `known-defects.txt`: only T3, T4 and T23 replayed with `--runxfail`; 3 failed, exit 1 as expected for this diagnostic.
- `requirements-resolved.txt`: installed versions after the two repository requirements files were installed into a virtual environment.
- `run-metadata.json`: source revision, platform, Python version, commands, counts and execution time.

Moodle and Claude are stubbed by the suite. The `test-key-not-real` and `t0ken` values in test fixtures are dummy inputs, not credentials. No `.env`, real token or API key is included. The tests were executed through Codex on Zaid's computer; Codex also assisted with source inspection and report drafting. This does not replace Zaid's own Section 8 reflection or Section 9 AI-use disclosure.
