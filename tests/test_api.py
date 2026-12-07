from fastapi.testclient import TestClient

from jobfeed.api import app
from jobfeed.feed import is_fresher, normalize_city

client = TestClient(app)


def test_get_jobs_default_fresher_only():
    res = client.get("/jobs")
    assert res.status_code == 200
    jobs = res.json()
    assert isinstance(jobs, list)
    assert len(jobs) > 0
    assert all(is_fresher(j) for j in jobs)
    dates = [j.get("posted_on") or "" for j in jobs]
    assert dates == sorted(dates, reverse=True)


def test_get_jobs_by_city():
    res = client.get("/jobs", params={"city": "Pune"})
    assert res.status_code == 200
    jobs = res.json()
    assert jobs
    assert all(normalize_city(j["city"]) == "Pune" for j in jobs)
    assert all(is_fresher(j) for j in jobs)


def test_get_jobs_by_role_query():
    res = client.get("/jobs", params={"q": "analyst"})
    assert res.status_code == 200
    jobs = res.json()
    assert jobs
    assert all("analyst" in j["title"].lower() for j in jobs)
    assert all(is_fresher(j) for j in jobs)


def test_get_jobs_city_and_q():
    res = client.get("/jobs", params={"city": "Pune", "q": "analyst"})
    assert res.status_code == 200
    jobs = res.json()
    assert jobs
    assert all(normalize_city(j["city"]) == "Pune" for j in jobs)
    assert all("analyst" in j["title"].lower() for j in jobs)
    assert all(is_fresher(j) for j in jobs)


def test_get_jobs_fresher_only_false():
    all_jobs = client.get("/jobs", params={"fresher_only": "false"}).json()
    freshers = client.get("/jobs").json()
    assert len(all_jobs) > len(freshers)
    assert any(not is_fresher(j) for j in all_jobs)


def test_get_jobs_empty_result():
    res = client.get("/jobs", params={"city": "Atlantis", "q": "unicorn"})
    assert res.status_code == 200
    assert res.json() == []


def test_invalid_fresher_only_returns_422():
    res = client.get("/jobs", params={"fresher_only": "not-a-bool"})
    assert res.status_code == 422
