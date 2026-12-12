# 3. The implemented system

## 3.1 Clean-clone instructions

Prerequisites: Git, Python 3.11+, and a shell (commands below use Bash; on Windows use Git Bash and `source .venv/Scripts/activate`). Docker with Compose is needed for the live Moodle scenario. A valid Anthropic API key is needed for interactive responses, but not for automated tests.

```bash
git clone https://github.com/azghier1/Ai-Agent.git
cd Ai-Agent
git checkout main
git pull --ff-only
python -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt -r requirements-dev.txt
python -m pytest
cp .env.example .env
```

If the test-suite PR is still pending, check out `tests/p3-suite` before installing; use the final merged main for Appendix B. Before D1/D2 were repaired, the verified baseline was 26 passed and 3 xfailed. With the repair applied, the verified result is 28 passed and 1 xfailed (T23/D3). Moodle and Claude are stubbed; tests need no credentials or running services. On a machine with a SOCKS proxy configured, client initialization may fail if SOCKS support is unavailable. For this offline suite, unset proxy variables if necessary; do not alter tests to bypass the error.

Edit .env locally using the supplied template. Never commit or display it in the recording.

| Variable | Value or purpose |
|---|---|
| `ANTHROPIC_API_KEY` | Your own valid key for interactive chat |
| `MOODLE_SITE_URL` | http://localhost:8080 |
| `MOODLE_ADMIN_PASSWORD` | Choose a new local admin password |
| `MOODLE_URL` | http://localhost:8080 |
| `MOODLE_TOKEN` | Blank for mock mode; test student's token for real Moodle |
| `MOODLE_STUDENT_USERNAME` | student1 |
| `MOODLE_STUDENT_PASSWORD` | Choose a new local student password |

**Mock mode:** With MOODLE_TOKEN blank and the Anthropic key configured, run `python agent.py` for terminal chat or `python server.py` and open http://localhost:8000 for the web chat. Ask “Am I missing anything?” Mock data comes from sample_data.json; the model still needs a live API key. Stop with Ctrl+C.

**Live Moodle mode:** With Docker running, execute `docker compose up -d`, check `docker compose ps` and wait for installation (`docker compose logs -f moodle`). Open http://localhost:8080, sign in as admin and enable mobile web services under Site administration → General → Mobile app → Mobile settings. Fill the test-student credentials in .env and seed the sample course:

```bash
set -a; source .env; set +a
docker compose cp moodle/seed_sample_course.php moodle:/tmp/seed.php
docker compose exec -T -e STUDENT_USERNAME="$MOODLE_STUDENT_USERNAME" -e STUDENT_PASSWORD="$MOODLE_STUDENT_PASSWORD" moodle php /tmp/seed.php
python get_moodle_token.py
```

Enter the test student's credentials and put the token in MOODLE_TOKEN in .env. Run `python server.py`; in Moodle's Site administration → Appearance → Additional HTML → Before BODY is closed, insert `<script src="http://localhost:8000/embed.js"></script>` and save. Sign in as the seeded student and open the bubble. Ask “Am I missing anything?” Check whether the response identifies the missing reading reflection and late Python Basics Check and explains the syllabus late policy. This manual check is not a guarantee of model accuracy. Stop the server with Ctrl+C and Moodle with `docker compose down` (retains data). Do not expose this prototype to real student data: the API lacks per-student authentication. Live Moodle and Claude were not exercised in the offline test run.

## 3.2 Component inventory

These rows correspond to the eight components in P2 §6.3. Complete means the basic prototype responsibility exists, not that every quality target or use case has been met.

| P2 component | Implemented responsibility | File | Status |
|---|---|---|---|
| Moodle embedded launcher | Adds chat button and opens iframe on Moodle pages | `web/embed.js` | Complete |
| Chat panel | Collects questions and displays replies, lookup indicators and errors | `web/chat.html` | Complete |
| FastAPI | Serves UI, validates messages, keeps temporary sessions, exposes chat/reset/health routes; no verified caller identity | `server.py` | Partial |
| Agent orchestrator | Sends prompts and tools to Claude, dispatches tool requests and collects replies; no guaranteed source citations | `agent.py` | Partial |
| Seven read-only LMS tools | Exposes course, assignment, syllabus, module, page and announcement retrieval | `agent.py` | Complete |
| LMS adapter | Retrieves Moodle data with configured token or mock data; normalizes HTML and calculates assignment status; no dedicated seven-day filter | `lms.py`, `sample_data.json` | Partial |
| Moodle REST service | External Moodle 5.3 service and PostgreSQL record store; seeded example course | `docker-compose.yml`, `moodle/seed_sample_course.php`, `get_moodle_token.py` | Complete |
| Anthropic Claude API | External provider for inference and tool requests | `agent.py`, `server.py` | Complete |

Request path: Moodle launcher → chat iframe → FastAPI /api/chat → agent → Claude. When Claude requests a tool, the agent calls the LMS adapter, which retrieves Moodle data and returns it to the model. Academic records remain in Moodle; selected tool results and chat context are sent to Claude. Credentials remain server-side.

## 3.3 Deviations from P2 design

| P2 design/target | Current implementation and reason or gap |
|---|---|
| Per-student identity (QR-03, QAS-02) | Single configured test token; LTI 1.3 authentication was deferred. T23 remains an expected failure. A browser session ID is not authentication. |
| Cross-course seven-day deadline aggregation (FR-06) | No deterministic seven-day filtering function; Claude interprets dates. D4 remains open. |
| Source citations (UC-01) | Answers may include course information but there is no enforced source-reference contract; D5 remains open. |
| Deadline ordering (FR-05, UC-02 A2) | Original adapter preserved Moodle order. D1/D2 fix sorts normalized UTC due dates ascending and puts missing dates last; T3/T4 directly check both behaviors. |
| Performance (QR-01, QAS-01) | S-01 measured p95 of 13.26 s against the 5 s target at 20 concurrent users. Sequential model/tool/API calls remain a limitation; no measured compliance claim. |

These gaps reflect prototype scope rather than a replacement architecture. The layered presentation, FastAPI, agent, adapter and external services remain consistent with P2. Automated tests cover selected deterministic behavior, not live Claude answer quality or full end-to-end deployment.
