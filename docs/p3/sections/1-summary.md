# 1 Executive summary

**What we built, in two sentences.** A read-only study assistant for students that sits as a chat bubble inside a self-hosted Moodle 5.3 course site and answers questions about the student's own courses: what is due, what is missing, their grades, the syllabus, course pages and announcements. It uses Claude with seven read-only tools that read Moodle with the student's own access, and it tutors without doing graded work.

**What works end to end today.** A student opens the CS101 sample course, clicks the chat bubble and asks "Am I missing anything?"; the agent reads the student's assignments from Moodle and answers that Reading Reflection 1 is missing and the Python Basics Check was late, citing the syllabus late policy on request. The same flow runs from the terminal and is covered by 23 automated tests (29 cases) that need no Moodle, network or API key.

**What does not work, or was not built.** There is no per-student sign-in: the prototype reads Moodle with one configured test student's token, so QR-03 is not met (defect D3). Answers do not cite their source page (UC-01 step 4), there is no seven-day "due soon" filter (FR-06), and responses take 8.6 s at the median and 13.3 s at the 95th percentile with 20 users, against the 5 s target in QR-01 (spike S-01). Our tests found that assignments are not sorted by due date (D1, D2).

**The single most important thing we learned.** Writing each test's expected result from the requirement rather than from what the code did is what exposed D1 and D2: the code had run correctly in every demo, because the sample course happened to list its assignments in date order.
