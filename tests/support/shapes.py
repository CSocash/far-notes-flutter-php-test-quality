"""Checks that a response has exactly the documented fields, each with the right type (API-02).
Types are compared strictly, because in Python True == 1 and isinstance(True, int)."""

SECTION = {"id": int, "regulation": str, "isLocked": bool, "subsections": list}
STUDY_ITEM = {"id": int, "code": str, "title": str, "covered": bool, "date": str, "notes": str}


def check_shape(value, shape, name):
    assert type(value) is dict, f"{name} is {value!r}, not an object"
    assert {field: type(v) for field, v in value.items()} == shape, f"{name} has the wrong fields or types"


def check_study_item(item):
    check_shape(item, STUDY_ITEM, "the study item")


def check_sections(sections):
    assert type(sections) is list and sections, "the list of sections is empty or isn't a list"
    for section in sections:
        check_shape(section, SECTION, f"section {section.get('regulation')!r}")
        assert section["subsections"], f"section {section['regulation']!r} has no study items"
        for item in section["subsections"]:
            check_study_item(item)


def json_of(res):
    """The body of a successful JSON response."""
    assert res.status == 200, res.text()
    assert res.headers["content-type"] == "application/json; charset=utf-8"
    return res.json()
