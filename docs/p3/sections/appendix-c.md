# Appendix C Repository map

The top two levels of https://github.com/azghier1/Ai-Agent at the `p3` tag.

```
Ai-Agent/
├── agent.py                  agent core: tutor instructions, the 7 read-only tools, the tool-calling loop
├── lms.py                    LMS adapter: MoodleLMS (Moodle web services) and MockLMS (sample data)
├── server.py                 web server: chat page, chat bubble script, POST /api/chat
├── get_moodle_token.py       gets a student's Moodle token
├── sample_data.json          the offline course MockLMS serves
├── docker-compose.yml        Moodle 5.3 and PostgreSQL
├── requirements.txt          runtime dependencies
├── requirements-dev.txt      test dependencies (pytest, pytest-cov, httpx)
├── pytest.ini                test configuration
├── .env.example              settings to copy into .env (no real keys)
├── README.md, ONBOARDING.md  how to run the system and how the team works
├── web/
│   ├── chat.html             the chat panel
│   └── embed.js              the Moodle chat bubble
├── moodle/
│   └── seed_sample_course.php   creates the CS101 course and test student
├── tests/
│   ├── conftest.py           Moodle and Claude stubs
│   ├── test_lms_moodle.py    adapter tests
│   ├── test_agent.py         agent loop and tool tests
│   └── test_server.py        chat API tests
├── spikes/
│   └── S-01-latency/         P2 latency spike: script, results, README
├── docs/
│   ├── p2/                   P2 report sources, diagrams and PDF
│   └── p3/                   this report: sections, test evidence, work plan, build script
└── .github/
    └── pull_request_template.md
```
