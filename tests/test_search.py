from jobfeed.feed import search

SAMPLE = [
    {
        "id": "A",
        "title": "Data Analyst",
        "company": "Acme Labs",
        "city": "Pune",
        "experience": "0-2 yrs",
        "posted_on": "2026-11-10",
        "url": "https://jobs.example.com/a",
    },
    {
        "id": "B",
        "title": "Senior Data Analyst",
        "company": "Orbit Retail",
        "city": "pune",
        "experience": "5+ years",
        "posted_on": "2026-11-20",
        "url": "https://jobs.example.com/b",
    },
    {
        "id": "C",
        "title": "Frontend Developer",
        "company": "Quanta AI",
        "city": "bangalore",
        "experience": "Fresher",
        "posted_on": "2026-11-15",
        "url": "https://jobs.example.com/c",
    },
    {
        "id": "D",
        "title": "Marketing Intern",
        "company": "Kite Finance",
        "city": "Bengaluru",
        "experience": "Internship",
        "posted_on": "2026-11-05",
        "url": "https://jobs.example.com/d",
    },
    {
        "id": "E",
        "title": "Backend Engineer",
        "company": "Pixel Foods",
        "city": "Hyderabad",
        "experience": "1-3 years",
        "posted_on": "2026-11-25",
        "url": "https://jobs.example.com/e",
    },
]


def _ids(jobs):
    return [j["id"] for j in jobs]


def test_city_filter():
    assert _ids(search(SAMPLE, city="Hyderabad", fresher_only=False)) == ["E"]


def test_role_substring_search():
    assert _ids(search(SAMPLE, role_contains="Analyst", fresher_only=False)) == ["B", "A"]


def test_case_insensitive_city_and_role():
    by_city = search(SAMPLE, city="PUNE", fresher_only=False)
    assert _ids(by_city) == ["B", "A"]

    by_alias = search(SAMPLE, city="Bangalore", fresher_only=True)
    assert _ids(by_alias) == ["C", "D"]

    by_role = search(SAMPLE, role_contains="analyst", fresher_only=False)
    assert _ids(by_role) == ["B", "A"]


def test_fresher_only_default():
    assert _ids(search(SAMPLE)) == ["E", "C", "A", "D"]


def test_fresher_only_false_includes_experienced():
    assert _ids(search(SAMPLE, fresher_only=False)) == ["E", "B", "C", "A", "D"]


def test_combined_filters():
    assert _ids(
        search(SAMPLE, city="pune", role_contains="analyst", fresher_only=True)
    ) == ["A"]
    assert _ids(
        search(SAMPLE, city="Pune", role_contains="analyst", fresher_only=False)
    ) == ["B", "A"]


def test_empty_results():
    assert search(SAMPLE, city="Remote") == []
    assert search(SAMPLE, role_contains="astronaut") == []


def test_missing_optional_fields():
    sparse = [
        {"id": "S1", "title": "Data Analyst", "city": "Pune", "posted_on": "2026-11-12"},
        {"id": "S2", "company": "Acme", "city": "Pune", "experience": "Fresher", "posted_on": "2026-11-18"},
        {"id": "S3", "title": "Analyst", "experience": "Fresher", "posted_on": "2026-11-01"},
        {"id": "S4", "title": "Analyst Intern", "city": "Mumbai", "experience": "Fresher"},
    ]
    # Missing experience → excluded when fresher_only; S2 still matches city
    assert _ids(search(sparse, city="Pune", fresher_only=True)) == ["S2"]
    assert "S1" not in _ids(search(sparse, fresher_only=True))
    # Missing title → no role match
    assert _ids(search(sparse, role_contains="Analyst", fresher_only=False)) == [
        "S1",
        "S3",
        "S4",
    ]
    # Missing city → excluded by city filter
    assert _ids(search(sparse, city="Pune", fresher_only=False)) == ["S2", "S1"]
    # Missing posted_on sorts after dated jobs
    assert _ids(search(sparse, role_contains="Analyst", fresher_only=True)) == ["S3", "S4"]


def test_original_collection_unchanged():
    original = [dict(j) for j in SAMPLE]
    snapshot = [dict(j) for j in original]
    result = search(original, city="Pune", role_contains="Analyst", fresher_only=True)
    assert original == snapshot
    assert result is not original
    assert len(original) == len(SAMPLE)
    if result:
        result[0]["title"] = "MUTATED"
        assert original == snapshot


def test_none_and_empty_filters_are_noops():
    all_freshers = _ids(search(SAMPLE, city=None, role_contains=None, fresher_only=True))
    assert _ids(search(SAMPLE, city="", role_contains="", fresher_only=True)) == all_freshers
    assert _ids(search(SAMPLE, city="  ", role_contains="  ", fresher_only=True)) == all_freshers
