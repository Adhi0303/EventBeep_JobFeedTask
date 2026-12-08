"""Tests for search() and the FastAPI app. tests/test_feed.py is the original and is left untouched."""
from fastapi.testclient import TestClient

from app import app
from jobfeed.feed import load, search, fresher_feed

client = TestClient(app)


def job(**kw):
    base = {"id": "J1", "company": "Acme Labs", "title": "Data Analyst", "city": "Pune",
            "experience": "Fresher", "posted_on": "2026-11-01", "url": "https://x/1"}
    return dict(base, **kw)


# --- search() ---
def test_search_defaults_to_fresher_only():
    jobs = [job(id="A"), job(id="B", experience="5+ years", url="https://x/2", title="Backend Engineer")]
    assert [j["id"] for j in search(jobs)] == ["A"]


def test_fresher_only_false_includes_all_experience_levels():
    jobs = [job(id="A"), job(id="B", experience="5+ years", url="https://x/2", title="Backend Engineer")]
    assert {j["id"] for j in search(jobs, fresher_only=False)} == {"A", "B"}


def test_fresher_only_false_still_dedupes():
    jobs = [job(id="A"), job(id="B", title="DATA ANALYST", url="https://x/1?utm_source=feed")]
    assert [j["id"] for j in search(jobs, fresher_only=False)] == ["A"]


def test_city_matches_aliases_and_case_on_both_sides():
    jobs = [job(id="A", city="Bengaluru"), job(id="B", city="bangalore", title="Backend Engineer", url="https://x/2"),
            job(id="C", city="Pune", title="Sales Executive", url="https://x/3")]
    for query in ("bangalore", "BENGALURU", "  Bangalore "):
        assert {j["id"] for j in search(jobs, city=query)} == {"A", "B"}
    assert [j["id"] for j in search(jobs, city="pune")] == ["C"]


def test_role_contains_is_case_insensitive_and_trimmed():
    jobs = [job(id="A", title="DATA ANALYST"), job(id="B", title="Backend Engineer", url="https://x/2")]
    assert [j["id"] for j in search(jobs, role_contains="  analyst ")] == ["A"]


def test_blank_filters_are_ignored():
    jobs = [job(id="A"), job(id="B", title="Backend Engineer", city="Mumbai", url="https://x/2")]
    assert len(search(jobs, city="  ", role_contains="  ")) == 2


def test_different_jobs_sharing_a_url_are_both_found():
    jobs = [job(id="A", title="Data Analyst", url="https://x/1"),
            job(id="B", title="Backend Engineer", posted_on="2026-11-02", url="https://x/1")]
    assert [j["id"] for j in search(jobs)] == ["B", "A"]


def test_search_works_without_ids_and_with_numeric_ids():
    no_ids = [{"company": "A", "title": "T1", "city": "Pune", "experience": "Fresher", "posted_on": "2026-11-01"},
              {"company": "B", "title": "T2", "city": "Pune", "experience": "Fresher", "posted_on": "2026-11-01"}]
    assert [j["title"] for j in search(no_ids)] == ["T1", "T2"]   # ties keep input order
    numeric = [job(id=0, title="X"), job(id=1, title="Y")]
    assert [j["id"] for j in search(numeric)] == [0, 1]


def test_results_are_newest_first_with_id_tiebreak():
    jobs = [job(id="B", posted_on="2026-11-05", title="B", url="https://x/b"),
            job(id="C", posted_on="2026-11-20", title="C", url="https://x/c"),
            job(id="A", posted_on="2026-11-05", title="A", url="https://x/a")]
    assert [j["id"] for j in search(jobs)] == ["C", "A", "B"]


def test_search_normalizes_city_and_does_not_mutate_input():
    jobs = [job(city="bangalore")]
    assert search(jobs)[0]["city"] == "Bengaluru"
    assert jobs[0]["city"] == "bangalore"


def test_no_match_returns_empty_list():
    assert search([job()], city="Chennai") == []
    assert search([job()], role_contains="astronaut") == []


def test_search_with_no_filters_matches_fresher_feed_on_real_data():
    jobs = load()
    assert sorted(j["id"] for j in search(jobs)) == sorted(j["id"] for j in fresher_feed(jobs))


# --- HTTP API ---
def test_root_is_a_readable_health_check():
    r = client.get("/")
    assert r.status_code == 200
    body = r.json()
    assert body["status"] == "ok"
    assert body["links"]["api_docs"] == "/docs"


def test_ui_page_is_served_as_html():
    r = client.get("/ui")
    assert r.status_code == 200
    assert r.headers["content-type"].startswith("text/html")
    assert "<html" in r.text and "/jobs?" in r.text


def test_root_links_to_the_ui_page():
    assert client.get("/").json()["links"]["web_page"] == "/ui"


def test_jobs_returns_json_list_newest_first():
    r = client.get("/jobs")
    assert r.status_code == 200
    jobs = r.json()
    assert len(jobs) == 164 and r.headers["x-total-count"] == "164"
    dates = [j["posted_on"] for j in jobs]
    assert dates == sorted(dates, reverse=True)


def test_jobs_city_and_q_example_from_the_task():
    r = client.get("/jobs", params={"city": "Pune", "q": "analyst"})
    assert r.status_code == 200
    jobs = r.json()
    assert jobs and all(j["city"] == "Pune" and "analyst" in j["title"].lower() for j in jobs)


def test_jobs_city_alias_over_http():
    a = client.get("/jobs", params={"city": "bangalore"}).json()
    b = client.get("/jobs", params={"city": "Bengaluru"}).json()
    assert a == b and a and all(j["city"] == "Bengaluru" for j in a)


def test_jobs_fresher_only_false_returns_more():
    assert len(client.get("/jobs", params={"fresher_only": "false"}).json()) == 231


def test_jobs_limit_caps_results_but_reports_total():
    r = client.get("/jobs", params={"limit": 5})
    assert len(r.json()) == 5
    assert r.headers["x-total-count"] == "164"


def test_jobs_invalid_limit_is_rejected():
    assert client.get("/jobs", params={"limit": 0}).status_code == 422
    assert client.get("/jobs", params={"limit": "abc"}).status_code == 422


def test_jobs_unknown_city_gives_empty_list_not_error():
    r = client.get("/jobs", params={"city": "Atlantis"})
    assert r.status_code == 200 and r.json() == []
