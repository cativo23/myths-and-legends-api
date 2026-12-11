"""OpenAPI documents the list's `q` and the deprecated search (spec 009, FR-006 to FR-008).

The web repo generates its client from this document, so the deprecation and
the new parameter have to be visible in the schema, not only in the code.
"""
from app.main import app

LIST = "/api/v1/entities/"
SEARCH = "/api/v1/entities/search"


def test_should_mark_the_search_endpoint_deprecated_and_point_to_the_list():
    operation = app.openapi()["paths"][SEARCH]["get"]

    assert operation["deprecated"] is True
    assert "`q`" in operation["description"]


def test_should_document_q_on_the_list_as_an_optional_bounded_string():
    parameters = app.openapi()["paths"][LIST]["get"]["parameters"]
    q = next(p for p in parameters if p["name"] == "q")

    assert q["required"] is False
    # `str | None` renders as anyOf [string, null]; the bounds sit on the string branch.
    string_schema = next(s for s in q["schema"]["anyOf"] if s.get("type") == "string")
    assert (string_schema["minLength"], string_schema["maxLength"]) == (1, 200)


def test_should_not_deprecate_the_list():
    assert "deprecated" not in app.openapi()["paths"][LIST]["get"]


def test_should_report_api_version_0_2_1():
    assert app.openapi()["info"]["version"] == "0.2.1"
