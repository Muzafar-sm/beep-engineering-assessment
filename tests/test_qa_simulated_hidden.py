"""Simulated hiring-grader edge cases — NOT Beep's actual hidden tests.

These exercises search() and GET /jobs against ISSUE.md and the real schema:
id, title, company, city, experience, posted_on, url.
Fresher eligibility uses existing is_fresher / min_years only.
"""
import copy

import pytest
from fastapi.testclient import TestClient

from jobfeed.api import app
from jobfeed.feed import is_fresher, load, min_years, normalize_city, search

client = TestClient(app)

REAL = load()

BASE = [
    {
        "id": "Q1",
        "title": "Junior Data Analyst",
        "company": "Acme Labs",
        "city": "Pune",
        "experience": "0-2 yrs",
        "posted_on": "2026-11-10",
        "url": "https://jobs.example.com/q1",
    },
    {
        "id": "Q2",
        "title": "DATA ANALYST",
        "company": "Orbit Retail",
        "city": "pune",
        "experience": "5+ years",
        "posted_on": "2026-11-20",
        "url": "https://jobs.example.com/q2",
    },
    {
        "id": "Q3",
        "title": "Frontend Developer",
        "company": "Quanta AI",
        "city": "Bangalore",
        "experience": "Fresher",
        "posted_on": "2026-11-15",
        "url": "https://jobs.example.com/q3",
    },
    {
        "id": "Q4",
        "title": "Marketing Intern",
        "company": "Kite Finance",
        "city": "Bengaluru",
        "experience": "Internship",
        "posted_on": "2026-11-05",
        "url": "https://jobs.example.com/q4",
    },
    {
        "id": "Q5",
        "title": "Backend Engineer",
        "company": "Pixel Foods",
        "city": "Hyderabad",
        "experience": "1-3 years",
        "posted_on": "2026-11-25",
        "url": "https://jobs.example.com/q5",
    },
    {
        "id": "Q6",
        "title": "Senior Manager",
        "company": "Lotus Health",
        "city": "Mumbai",
        "experience": "3-5 years",
        "posted_on": "2026-11-01",
        "url": "https://jobs.example.com/q6",
    },
]


def _ids(rows):
    return [j["id"] for j in rows]


# --- Part 1: search() -------------------------------------------------------

def test_sim_empty_jobs_collection():
    assert search([]) == []
    assert search([], city="Pune", role_contains="analyst", fresher_only=False) == []


def test_sim_no_optional_filters_defaults_to_fresher_newest_first():
    got = search(BASE)
    assert _ids(got) == ["Q5", "Q3", "Q1", "Q4"]
    assert all(is_fresher(j) for j in got)


def test_sim_city_filter_case_variants():
    assert _ids(search(BASE, city="PUNE", fresher_only=False)) == ["Q2", "Q1"]
    assert _ids(search(BASE, city="pune", fresher_only=False)) == ["Q2", "Q1"]
    assert _ids(search(BASE, city="Bangalore", fresher_only=True)) == ["Q3", "Q4"]


def test_sim_role_filter_case_variants():
    assert _ids(search(BASE, role_contains="ANALYST", fresher_only=False)) == ["Q2", "Q1"]
    assert _ids(search(BASE, role_contains="analyst", fresher_only=False)) == ["Q2", "Q1"]


def test_sim_partial_role_match():
    assert _ids(search(BASE, role_contains="Data", fresher_only=False)) == ["Q2", "Q1"]
    assert _ids(search(BASE, role_contains="end", fresher_only=False)) == ["Q5", "Q3"]


def test_sim_no_matching_city():
    assert search(BASE, city="Atlantis") == []


def test_sim_no_matching_role():
    assert search(BASE, role_contains="astronaut") == []


def test_sim_city_and_role_combined():
    assert _ids(search(BASE, city="Pune", role_contains="analyst", fresher_only=True)) == ["Q1"]
    assert _ids(search(BASE, city="Pune", role_contains="analyst", fresher_only=False)) == [
        "Q2",
        "Q1",
    ]


def test_sim_fresher_only_true_uses_existing_helpers():
    for j in search(BASE, fresher_only=True):
        assert is_fresher(j)
        assert min_years(j["experience"]) <= 1


def test_sim_fresher_only_false_includes_experienced():
    ids = _ids(search(BASE, fresher_only=False))
    assert "Q2" in ids and "Q6" in ids
    assert ids == ["Q5", "Q2", "Q3", "Q1", "Q4", "Q6"]


def test_sim_missing_optional_fields():
    sparse = [
        {"id": "M1", "title": "Analyst", "city": "Pune"},  # no experience
        {"id": "M2", "city": "Pune", "experience": "Fresher", "posted_on": "2026-11-18"},
        {"id": "M3", "title": "Analyst", "experience": "Fresher", "posted_on": "2026-11-02"},
        {"id": "M4", "title": "Analyst", "city": "Pune", "experience": "Fresher"},
    ]
    assert "M1" not in _ids(search(sparse, fresher_only=True))
    assert _ids(search(sparse, city="Pune", fresher_only=True)) == ["M2", "M4"]
    assert "M2" not in _ids(search(sparse, role_contains="Analyst", fresher_only=False))
    assert "M3" not in _ids(search(sparse, city="Pune", fresher_only=False))


def test_sim_none_field_values():
    rows = [
        {
            "id": "N1",
            "title": None,
            "company": "Acme",
            "city": "Pune",
            "experience": "Fresher",
            "posted_on": "2026-11-10",
            "url": None,
        },
        {
            "id": "N2",
            "title": "Data Analyst",
            "company": "Acme",
            "city": None,
            "experience": "Fresher",
            "posted_on": "2026-11-11",
            "url": "https://x",
        },
        {
            "id": "N3",
            "title": "Data Analyst",
            "company": "Acme",
            "city": "Pune",
            "experience": None,
            "posted_on": "2026-11-12",
            "url": "https://x",
        },
    ]
    # N2 matches role + fresher; N1 has title None; N3 has experience None
    assert _ids(search(rows, role_contains="Analyst", fresher_only=True)) == ["N2"]
    assert _ids(search(rows, city="Pune", fresher_only=True)) == ["N1"]
    assert _ids(search(rows, fresher_only=False)) == ["N3", "N2", "N1"]
    # Non-string field types must not crash search
    weird = [
        {"id": "W1", "title": "Analyst", "city": 123, "experience": "Fresher"},
        {"id": "W2", "title": "Analyst", "city": "Pune", "experience": 0},
    ]
    assert search(weird, city="Pune", fresher_only=True) == []
    assert search(weird, role_contains="Analyst", fresher_only=False) == [
        {"id": "W1", "title": "Analyst", "city": 123, "experience": "Fresher"},
        {"id": "W2", "title": "Analyst", "city": "Pune", "experience": 0},
    ]


def test_sim_empty_string_filters_are_noops():
    assert _ids(search(BASE, city="", role_contains="")) == _ids(search(BASE))
    assert _ids(search(BASE, city="   ", role_contains="  ")) == _ids(search(BASE))


def test_sim_duplicate_jobs_are_returned_not_collapsed_by_search():
    dup = [dict(BASE[0]), dict(BASE[0])]
    got = search(dup, fresher_only=True)
    assert len(got) == 2
    assert _ids(got) == ["Q1", "Q1"]


def test_sim_original_dataset_unchanged():
    jobs = copy.deepcopy(REAL[:20])
    before = copy.deepcopy(jobs)
    result = search(jobs, city="Pune", role_contains="a", fresher_only=False)
    assert jobs == before
    if result:
        result[0]["title"] = "__mut__"
        assert jobs == before


def test_sim_unexpected_but_valid_experience_and_remote_city():
    rows = [
        {
            "id": "U1",
            "title": "Support Associate",
            "company": "X",
            "city": "Remote",
            "experience": "Freshers welcome",
            "posted_on": "2026-11-09",
            "url": "https://x/u1",
        },
        {
            "id": "U2",
            "title": "Platform Engineer",
            "company": "Y",
            "city": "Gurgaon",
            "experience": "0 to 1 year",
            "posted_on": "2026-11-08",
            "url": "https://x/u2",
        },
        {
            "id": "U3",
            "title": "Ops Lead",
            "company": "Z",
            "city": "delhi",
            "experience": "2+ years",
            "posted_on": "2026-11-07",
            "url": "https://x/u3",
        },
    ]
    assert is_fresher(rows[0]) and is_fresher(rows[1]) and not is_fresher(rows[2])
    assert _ids(search(rows, city="Remote", fresher_only=True)) == ["U1"]
    assert _ids(search(rows, city="Gurugram", fresher_only=True)) == ["U2"]
    assert _ids(search(rows, city="New Delhi", fresher_only=False)) == ["U3"]


def test_sim_real_dataset_schema_and_sort():
    assert len(REAL) == 325
    keys = {"id", "title", "company", "city", "experience", "posted_on", "url"}
    assert all(keys <= set(j) for j in REAL)
    got = search(REAL, fresher_only=False)
    assert len(got) == 325
    dates = [j["posted_on"] for j in got]
    assert dates == sorted(dates, reverse=True)


# --- Part 2: API ------------------------------------------------------------

def test_sim_api_no_query_params():
    res = client.get("/jobs")
    assert res.status_code == 200
    body = res.json()
    assert isinstance(body, list)
    assert body and all(is_fresher(j) for j in body)


def test_sim_api_valid_city():
    res = client.get("/jobs", params={"city": "Pune"})
    assert res.status_code == 200
    body = res.json()
    assert body
    assert all(normalize_city(j["city"]) == "Pune" for j in body)


def test_sim_api_valid_role_query():
    res = client.get("/jobs", params={"q": "analyst"})
    assert res.status_code == 200
    body = res.json()
    assert body
    assert all("analyst" in j["title"].lower() for j in body)


def test_sim_api_city_and_role_together():
    res = client.get("/jobs", params={"city": "Pune", "q": "analyst"})
    assert res.status_code == 200
    body = res.json()
    assert isinstance(body, list)
    assert all(
        normalize_city(j["city"]) == "Pune" and "analyst" in j["title"].lower()
        for j in body
    )


def test_sim_api_fresher_only_true_explicit():
    res = client.get("/jobs", params={"fresher_only": "true"})
    assert res.status_code == 200
    assert all(is_fresher(j) for j in res.json())


def test_sim_api_fresher_only_false():
    res = client.get("/jobs", params={"fresher_only": "false"})
    assert res.status_code == 200
    body = res.json()
    assert len(body) == 325
    assert any(not is_fresher(j) for j in body)


def test_sim_api_empty_query_parameters():
    res = client.get("/jobs?city=&q=")
    assert res.status_code == 200
    assert all(is_fresher(j) for j in res.json())


def test_sim_api_unknown_city_and_role():
    assert client.get("/jobs", params={"city": "Atlantis"}).json() == []
    assert client.get("/jobs", params={"q": "unicorn-engineer"}).json() == []


def test_sim_api_invalid_boolean():
    res = client.get("/jobs", params={"fresher_only": "maybe"})
    assert res.status_code == 422
    assert "detail" in res.json()


def test_sim_api_url_encoded_search_terms():
    res = client.get("/jobs?q=data%20analyst&city=Pune")
    assert res.status_code == 200
    body = res.json()
    assert all("data analyst" in j["title"].lower() for j in body)
    assert all(normalize_city(j["city"]) == "Pune" for j in body)


def test_sim_api_repeated_query_parameters():
    # FastAPI/Starlette keeps the last value for plain Query(str) params.
    res = client.get("/jobs?city=Pune&city=Mumbai&fresher_only=false")
    assert res.status_code == 200
    body = res.json()
    assert body
    assert all(normalize_city(j["city"]) == "Mumbai" for j in body)


def test_sim_api_response_is_json_list_not_envelope():
    res = client.get("/jobs?fresher_only=false")
    assert res.status_code == 200
    assert res.headers["content-type"].startswith("application/json")
    assert isinstance(res.json(), list)
    assert set(res.json()[0]) >= {
        "id",
        "title",
        "company",
        "city",
        "experience",
        "posted_on",
        "url",
    }
