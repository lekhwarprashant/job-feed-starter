from fastapi.testclient import TestClient

from jobfeed.api import app
from jobfeed.feed import is_fresher

client = TestClient(app)


def test_jobs_response_shape():
    r = client.get("/jobs")
    assert r.status_code == 200
    body = r.json()
    assert set(body) == {"count", "jobs"}
    assert body["count"] == len(body["jobs"]) > 0
    assert all(is_fresher(j) for j in body["jobs"])


def test_city_and_q_are_mapped_to_filters():
    body = client.get("/jobs", params={"city": "Pune", "q": "analyst"}).json()
    assert body["count"] >= 1
    for job in body["jobs"]:
        assert job["city"] == "Pune"
        assert "analyst" in job["title"].lower()


def test_results_are_newest_first():
    dates = [j["posted_on"] for j in client.get("/jobs").json()["jobs"]]
    assert dates == sorted(dates, reverse=True)


def test_empty_result_is_200():
    r = client.get("/jobs", params={"q": "astronaut"})
    assert r.status_code == 200
    assert r.json() == {"count": 0, "jobs": []}


def test_fresher_only_false_returns_more():
    default = client.get("/jobs").json()["count"]
    everything = client.get("/jobs", params={"fresher_only": "false"}).json()["count"]
    assert everything > default


def test_invalid_inputs_return_422():
    assert client.get("/jobs", params={"fresher_only": "maybe"}).status_code == 422
    assert client.get("/jobs", params={"q": "x" * 101}).status_code == 422


def test_root_redirects_to_docs():
    r = client.get("/", follow_redirects=False)
    assert r.status_code == 307
    assert r.headers["location"] == "/docs"


def test_vercel_entrypoint_exposes_app():
    import app as entrypoint

    assert entrypoint.app is app


def test_only_get_is_allowed():
    assert client.post("/jobs").status_code == 405
