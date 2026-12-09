from jobfeed.feed import load, search, fresher_feed, normalize_city, min_years, is_fresher, dedupe

JOBS = load()


def test_default_is_fresher_only_and_newest_first():
    out = search(JOBS)
    assert out and all(is_fresher(j) for j in out)
    dates = [j["posted_on"] for j in out]
    assert dates == sorted(dates, reverse=True)


def test_city_filter_is_case_and_alias_insensitive():
    assert {j["city"] for j in search(JOBS, city="pune")} == {"Pune"}
    assert search(JOBS, city="bangalore") == search(JOBS, city="Bengaluru")
    assert {j["city"] for j in search(JOBS, city="Navi Mumbai")} == {"Mumbai"}


def test_role_contains_is_case_insensitive_substring_of_title():
    out = search(JOBS, role_contains="ANALYST")
    assert out and all("analyst" in j["title"].lower() for j in out)


def test_fresher_only_false_returns_more():
    assert len(search(JOBS, fresher_only=False)) > len(search(JOBS))


def test_no_duplicates_in_results():
    out = search(JOBS, fresher_only=False)
    assert len(out) == len(dedupe(JOBS))


def test_combined_filters_and_no_match():
    out = search(JOBS, city="Pune", role_contains="analyst")
    assert all(j["city"] == "Pune" and "analyst" in j["title"].lower() for j in out)
    assert search(JOBS, city="Atlantis") == []


def test_search_matches_fresher_feed_when_unfiltered():
    assert {j["id"] for j in search(JOBS)} == {j["id"] for j in fresher_feed(JOBS)}


def test_empty_and_none_inputs_do_not_crash():
    assert search([]) == []
    assert search(JOBS, city="", role_contains="  ") == search(JOBS)
    assert min_years(None) is None and min_years("") is None
    assert normalize_city(None) == ""


def test_dedupe_keeps_distinct_posts_that_share_company_title_city():
    a = {"company": "X", "title": "Dev", "city": "Pune", "url": "https://x/1"}
    b = {"company": "X", "title": "Dev", "city": "Pune", "url": "https://x/2"}
    assert len(dedupe([a, b])) == 2
