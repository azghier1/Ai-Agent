# 7 Demonstration plan

| | |
|---|---|
| The end-to-end scenario we will show | A student opens the CS101 course in Moodle, clicks the Study Assistant chat bubble and asks "Am I missing anything?". The request goes from the chat panel to the agent server, the agent calls the `list_my_assignments` tool, the Moodle adapter reads the student's assignments and submission status through Moodle web services, and Claude answers that Reading Reflection 1 is missing and the Python Basics Check was late. A follow-up, "How much will I lose on the reflection?", reads the syllabus late policy. This exercises FR-01, FR-02, FR-04 and UC-02 end to end. |
| Who presents which part | Title: John. Problem and scope: Erik. System picture and scenario narration: Ahmad (John drives the screen). Testing: Zaid. Traceability and limitations: Daniel. Then each of the six members speaks for about two minutes about their own contribution. |
| What we will show live vs. from a recording | The whole demonstration is a recorded video (no class slot), recorded by the team together on one call. The scenario runs on the real system with no cut in the middle; the member segments follow it. |
| Fallback if the live run fails | We record again; if a step still fails, we keep that take and say on camera what went wrong and why, as the demonstration guide asks. |
| Data we will use (no real personal data, no credentials) | The seeded CS101 sample course and the fictional test student `student1` from `moodle/seed_sample_course.php`. The data is seeded before recording and we say so. No `.env` file, token or password is shown on screen. |
