"""MoodleLMS adapter: what reaches the student from Moodle.

Each test names its ID (as listed in report section 4.3) and the source of its
expected result. Moodle is stubbed; see conftest.fake_moodle.
"""

import time

import pytest

DAY = 86400


def _assignment(id_, name, due, grade=10, intro="<p>Do it</p>"):
    return {"id": id_, "name": name, "duedate": due, "grade": grade, "intro": intro}


def _setup_assignments(fm, assignments, statuses):
    """statuses: {assignment id: (status, timemodified)}."""
    fm.replies["mod_assign_get_assignments"] = {"courses": [{"assignments": assignments}]}

    def status(data):
        st, modified = statuses[int(data["assignid"])]
        return {"lastattempt": {"submission": {"status": st, "timemodified": modified}}}

    fm.replies["mod_assign_get_submission_status"] = status


def test_T1_only_enrolled_courses_are_listed(fake_moodle):
    """T1 · FR-02: courses come from the student's own enrolment, looked up by the token's user."""
    fake_moodle.replies["core_webservice_get_site_info"] = {"userid": 42}
    fake_moodle.replies["core_enrol_get_users_courses"] = [{"id": 3, "fullname": "Intro", "shortname": "CS101"}]
    fake_moodle.replies["gradereport_overview_get_course_grades"] = {"grades": [{"courseid": 3, "grade": "7.00"}]}

    courses = fake_moodle.client.list_my_courses()

    assert courses == [{"id": 3, "name": "Intro", "code": "CS101", "current_grade": "7.00"}]
    enrol_call = next(c for c in fake_moodle.calls if c["wsfunction"] == "core_enrol_get_users_courses")
    assert enrol_call["userid"] == 42  # the token's own user, never another id


def test_T2_submission_status_reported_per_assignment(fake_moodle):
    """T2 · FR-04: each assignment carries the student's own submission status."""
    now = int(time.time())
    _setup_assignments(fake_moodle,
                       [_assignment(1, "Lab", now + 3 * DAY), _assignment(2, "Quiz", now + 4 * DAY)],
                       {1: ("submitted", now - DAY), 2: ("new", 0)})

    result = {a["name"]: a["my_status"] for a in fake_moodle.client.list_my_assignments(3)}

    assert result == {"Lab": "submitted", "Quiz": "new"}


@pytest.mark.xfail(strict=True, reason="Defect D1: list_my_assignments keeps Moodle's order")
def test_T3_assignments_listed_in_ascending_due_date(fake_moodle):
    """T3 · FR-05: "list assignments in ascending order of due date". Moodle returns them unordered here."""
    now = int(time.time())
    _setup_assignments(fake_moodle,
                       [_assignment(1, "Late one", now + 9 * DAY), _assignment(2, "Early one", now + 1 * DAY),
                        _assignment(3, "Middle", now + 5 * DAY)],
                       {1: ("new", 0), 2: ("new", 0), 3: ("new", 0)})

    names = [a["name"] for a in fake_moodle.client.list_my_assignments(3)]

    assert names == ["Early one", "Middle", "Late one"]


@pytest.mark.xfail(strict=True, reason="Defect D2: undated assignments are not moved after dated ones")
def test_T4_undated_assignments_come_after_dated_ones(fake_moodle):
    """T4 · UC-02 alternate flow A2: assignments with no due date are listed after all dated ones."""
    now = int(time.time())
    _setup_assignments(fake_moodle,
                       [_assignment(1, "No date", 0), _assignment(2, "Dated", now + DAY)],
                       {1: ("new", 0), 2: ("new", 0)})

    names = [a["name"] for a in fake_moodle.client.list_my_assignments(3)]

    assert names == ["Dated", "No date"]


@pytest.mark.parametrize("submitted_offset, expected_late", [(-1, False), (0, False), (1, True)])
def test_T5_late_boundary_at_due_time(fake_moodle, submitted_offset, expected_late):
    """T5 · UC-02 step 2 (submission status shown): a submission is late only if it arrives after the due time.
    Boundary values: 1 s before, exactly at, 1 s after the due time."""
    due = int(time.time()) - DAY
    _setup_assignments(fake_moodle, [_assignment(1, "Lab", due)], {1: ("submitted", due + submitted_offset)})

    (a,) = fake_moodle.client.list_my_assignments(3)

    assert a["late"] is expected_late


@pytest.mark.parametrize("due_offset, status, expected_missing", [
    (-60, "new", True),         # past due, nothing submitted
    (+3600, "new", False),      # not yet due
    (-60, "submitted", False),  # past due but submitted
    (0, "new", None),           # no due date at all (duedate 0): never missing
])
def test_T6_missing_classification(fake_moodle, due_offset, status, expected_missing):
    """T6 · FR-04 and UC-02 step 2: "missing" means past its due date and not submitted; no due date is never missing."""
    now = int(time.time())
    due = 0 if expected_missing is None else now + due_offset
    _setup_assignments(fake_moodle, [_assignment(1, "Lab", due)], {1: (status, now if status == "submitted" else 0)})

    (a,) = fake_moodle.client.list_my_assignments(3)

    assert a["missing"] is bool(expected_missing)


def test_T7_moodle_error_becomes_an_exception_not_fake_data(fake_moodle):
    """T7 · FR-07 and QAS-03: when Moodle refuses or fails, the adapter raises instead of returning invented data."""
    fake_moodle.replies["core_course_get_courses_by_field"] = {
        "exception": "moodle_exception", "message": "Course is not accessible"}

    with pytest.raises(RuntimeError, match="Course is not accessible"):
        fake_moodle.client.get_syllabus(999)


def test_T8_assignment_instructions_are_plain_text(fake_moodle):
    """T8 · UC-02 step 4 (student sees the instructions): HTML is reduced to readable text, scripts removed."""
    fake_moodle.replies["mod_assign_get_assignments"] = {"courses": [{"assignments": [
        _assignment(7, "Lab 1", 0, intro="<p>Write a <b>loop</b></p><script>alert(1)</script><ul><li>a</li><li>b</li></ul>")]}]}

    a = fake_moodle.client.get_assignment(3, 7)

    assert a["instructions"] == "Write a loop\na\nb"


def test_T9_unknown_page_is_an_error(fake_moodle):
    """T9 · UC-01 alternate flow A4: a source that cannot be found is reported, not substituted."""
    fake_moodle.replies["mod_page_get_pages_by_courses"] = {"pages": [{"coursemodule": 11, "name": "Notes", "content": "x"}]}

    with pytest.raises(ValueError, match="No page with id 99"):
        fake_moodle.client.get_page(3, "99")


def test_T10_announcements_come_from_the_news_forum_only(fake_moodle):
    """T10 · ADR-03 (read only what a question needs): announcements are the course's news forum, not other forums."""
    fake_moodle.replies["mod_forum_get_forums_by_courses"] = [
        {"id": 1, "type": "general"}, {"id": 4, "type": "news"}]
    fake_moodle.replies["mod_forum_get_forum_discussions"] = lambda d: {"discussions": [
        {"name": f"from forum {d['forumid']}", "created": 1700000000, "message": "<p>Hi</p>"}]}

    (ann,) = fake_moodle.client.list_announcements(3)

    assert ann["title"] == "from forum 4"


def test_T11_request_parameters_are_flattened_for_moodle(fake_moodle):
    """T11 · Moodle web-service REST format [R2 in 1.4]: arrays are sent as name[0]=value."""
    from lms import _flatten

    assert _flatten({"courseids": [5, 6], "options": [{"name": "a"}], "flag": True}) == {
        "courseids[0]": 5, "courseids[1]": 6, "options[0][name]": "a", "flag": 1}
