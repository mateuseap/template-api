"""With DATABASE_URL these run against a real database. Without it, against memory. The answers have to be the same."""

import pytest
from fastapi.testclient import TestClient

from app.main import app, project


@pytest.fixture(scope="module")
def api():
    with TestClient(app) as client:
        yield client


def test_an_item_is_added_ticked_and_removed(api):
    made = api.post("/items", json={"text": "  bread "})
    assert made.status_code == 201
    item = made.json()
    assert (item["text"], item["done"]) == ("bread", False)
    assert api.patch(f"/items/{item['id']}", json={"done": True}).json()["done"] is True
    assert {**item, "done": True} in api.get("/items").json()
    assert api.delete(f"/items/{item['id']}").status_code == 204
    assert api.delete(f"/items/{item['id']}").status_code == 404


@pytest.mark.parametrize("body", [{}, {"text": " "}, {"text": "x" * 201}, {"text": 7}, None])
def test_what_is_wrong_is_refused_with_a_sentence(api, body):
    answer = api.post("/items", json=body)
    assert answer.status_code == 422
    assert answer.json()["error"].endswith(".")


def test_it_says_what_it_is_and_what_prometheus_reads(api):
    assert api.get("/").json()["name"] == project["title"]
    assert api.get("/healthz").text == "ok"
    assert api.get("/nothing").status_code == 404
    said = api.get("/metrics").text
    assert 'http_request_duration_seconds_count{method="POST",route="/items",status="201"} 1.0' in said
    assert "/nothing" not in said


def test_a_browser_gets_a_page_with_every_route(api):
    page = api.get("/", headers={"accept": "text/html,*/*"})
    assert page.headers["content-type"].startswith("text/html")
    assert f"<title>{project['title']}</title>" in page.text
    for path in ("/items", "/items/{id}"):
        assert f"<code>{path}</code>" in page.text
