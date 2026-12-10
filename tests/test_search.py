import copy
from pathlib import Path

from jobfeed.feed import load, search, is_fresher, min_years, normalize_city

JOBS = [
    {"id": "1", "title": "Data Analyst", "company": "Acme", "city": "Pune",
     "experience": "0-2 yrs", "posted_on": "2026-11-10"},
    {"id": "2", "title": "Senior Data Analyst", "company": "Orbit", "city": "pune",
     "experience": "5+ years", "posted_on": "2026-11-20"},
    {"id": "3", "title": "Backend Engineer", "company": "Kite", "city": "bangalore",
     "experience": "Fresher", "posted_on": "2026-11-15"},
    {"id": "4", "title": "BUSINESS ANALYST", "company": "Lotus", "city": "Bengaluru",
     "experience": "1-3 years", "posted_on": "2026-11-25"},
]


def ids(results):
    return [j["id"] for j in results]


def test_no_filters_returns_freshers_newest_first():
    assert ids(search(JOBS)) == ["4", "3", "1"]


def test_city_filter_ignores_case_and_aliases():
    assert ids(search(JOBS, city="PUNE")) == ["1"]
    assert ids(search(JOBS, city="Bangalore")) == ["4", "3"]
    assert all(j["city"] == "Bengaluru" for j in search(JOBS, city="bangalore"))


def test_role_filter_is_case_insensitive_and_partial():
    assert ids(search(JOBS, role_contains="analyst")) == ["4", "1"]
    assert ids(search(JOBS, role_contains="ANALY")) == ["4", "1"]
    assert ids(search(JOBS, role_contains="  backend ")) == ["3"]


def test_fresher_only_false_returns_all_matches():
    assert ids(search(JOBS, fresher_only=False)) == ["4", "2", "3", "1"]
    assert ids(search(JOBS, city="Pune", role_contains="analyst", fresher_only=False)) == ["2", "1"]


def test_combined_city_and_role_filters():
    assert ids(search(JOBS, city="Pune", role_contains="analyst")) == ["1"]
    assert ids(search(JOBS, city="Bengaluru", role_contains="engineer")) == ["3"]


def test_empty_results():
    assert search(JOBS, role_contains="pilot") == []
    assert search(JOBS, city="Chennai") == []
    assert search([]) == []


def test_blank_filters_are_ignored():
    assert ids(search(JOBS, city="", role_contains="   ")) == ids(search(JOBS))


def test_input_is_not_mutated():
    before = copy.deepcopy(JOBS)
    search(JOBS, city="bangalore", role_contains="analyst")
    assert JOBS == before


def test_duplicates_are_removed():
    dup = dict(JOBS[0], id="1b", title="DATA ANALYST", city="PUNE")
    assert ids(search(JOBS + [dup], city="Pune")) == ["1"]


def test_missing_or_null_fields_do_not_crash():
    messy = [
        {"id": "a", "title": "Data Analyst", "experience": "Fresher"},          # no city/date
        {"id": "b", "title": None, "company": "X", "city": None, "experience": "Intern"},
        {"id": "c", "title": "Analyst", "company": "Y", "city": "Pune"},         # no experience
        {"id": "d", "title": "Analyst", "company": "Z", "city": "Pune",
         "experience": "0-1 years", "posted_on": "not a date"},
        "not a dict",
    ]
    assert ids(search(messy)) == ["a", "b", "d"]
    assert ids(search(messy, role_contains="analyst")) == ["a", "d"]
    assert ids(search(messy, city="pune", fresher_only=False)) == ["c", "d"]


def test_helpers_handle_none():
    assert normalize_city(None) == ""
    assert min_years(None) is None
    assert min_years("0 to 1 year") == 0
    assert is_fresher({}) is False


def test_real_data_pune_analyst():
    jobs = load(Path(__file__).resolve().parent.parent / "data" / "jobs.json")
    results = search(jobs, city="Pune", role_contains="analyst")
    assert results
    assert all(j["city"] == "Pune" and "analyst" in j["title"].lower() for j in results)
    assert all(is_fresher(j) for j in results)
