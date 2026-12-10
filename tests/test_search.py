from jobfeed.feed import is_fresher, min_years, normalize_city, search

JOBS = [
    {"id": "1", "title": "Data Analyst", "company": "Acme Labs", "city": "PUNE",
     "experience": "0-2 yrs", "posted_on": "2026-11-10", "url": "https://x/1"},
    {"id": "2", "title": "DATA ANALYST", "company": "acme labs", "city": "pune",
     "experience": "1-3 years", "posted_on": "2026-11-20",
     "url": "https://x/1?utm_source=feed"},
    {"id": "3", "title": "Backend Engineer", "company": "Nimbus Tech",
     "city": "bangalore", "experience": "Fresher",
     "posted_on": "2026-11-25", "url": "https://x/3"},
    {"id": "4", "title": "Senior Backend Engineer", "company": "Nimbus Tech",
     "city": "Bengaluru", "experience": "5+ years",
     "posted_on": "2026-11-28", "url": "https://x/4"},
    {"id": "5", "title": "Marketing Intern", "company": "Pixel Foods",
     "city": " Gurgaon ", "experience": "Internship", "url": "https://x/5"},
]


def test_normalize_city_aliases_case_and_whitespace():
    assert normalize_city("  BANGALORE ") == "Bengaluru"
    assert normalize_city("Navi   Mumbai") == "Mumbai"
    assert normalize_city("delhi") == "New Delhi"
    assert normalize_city("new delhi") == "New Delhi"
    assert normalize_city("Remote") == "Remote"


def test_min_years_ranges_and_fresher_words():
    assert min_years("0 to 1 year") == 0
    assert min_years("2+ years") == 2
    assert min_years("Freshers welcome") == 0
    assert min_years("Internship") == 0
    assert min_years("") is None
    assert is_fresher({"experience": "1-3 years"})
    assert not is_fresher({"experience": "2+ years"})


def test_search_city_alias_and_role_case_insensitive():
    result = search(JOBS, city="BANGALORE", role_contains="backend")
    # The 5+ years post is excluded by the fresher_only default.
    assert [j["id"] for j in result] == ["3"]
    assert result[0]["city"] == "Bengaluru"


def test_search_dedupes_and_keeps_newest_duplicate():
    result = search(JOBS, city=" pune ", role_contains="ANALYST")
    assert [j["id"] for j in result] == ["2"]  # newer duplicate wins
    assert result[0]["city"] == "Pune"


def test_search_empty_filters_and_missing_date_sorts_last():
    result = search(JOBS, city="  ", role_contains="")
    assert [j["id"] for j in result] == ["3", "2", "5"]
    assert result[-1]["city"] == "Gurugram"  # no posted_on -> last


def test_search_fresher_only_false_includes_senior():
    result = search(JOBS, role_contains="backend", fresher_only=False)
    assert [j["id"] for j in result] == ["4", "3"]  # newest first


def test_search_does_not_mutate_input():
    search(JOBS)
    assert JOBS[0]["city"] == "PUNE"
