"""Extra regression tests. tests/test_feed.py is the original and is left untouched."""
from jobfeed.feed import load, normalize_city, min_years, is_fresher, dedupe, fresher_feed


def job(**kw):
    base = {"id": "X", "company": "Acme Labs", "title": "Data Analyst", "city": "Pune",
            "experience": "Fresher", "posted_on": "2026-11-01", "url": "https://x/1"}
    return dict(base, **kw)


# --- normalize_city ---
def test_city_aliases_and_whitespace():
    assert normalize_city("Gurgaon") == "Gurugram"
    assert normalize_city("delhi") == "New Delhi"
    assert normalize_city("Navi Mumbai") == "Mumbai"
    assert normalize_city("  BENGALURU ") == "Bengaluru"
    assert normalize_city("Remote") == "Remote"


# --- min_years / is_fresher ---
def test_min_years_labels():
    assert min_years("0 to 1 year") == 0
    assert min_years("Freshers welcome") == 0
    assert min_years("Internship") == 0
    assert min_years("2+ years") == 2
    assert min_years("no number here") is None


def test_ranges_starting_at_zero_or_one_are_freshers():
    assert is_fresher(job(experience="0-2 yrs"))
    assert is_fresher(job(experience="1-3 years"))
    assert not is_fresher(job(experience="2+ years"))
    assert not is_fresher(job(experience="3-5 years"))


def test_missing_experience_is_not_a_fresher():
    assert not is_fresher({"title": "x"})


# --- dedupe ---
def test_dedupe_uses_city_aliases():
    a = job(city="Gurgaon", url="https://x/1")
    b = job(city="gurugram", url="https://x/2")
    assert len(dedupe([a, b])) == 1


def test_dedupe_tracking_param_copy_is_removed_whatever_the_params():
    a = job(url="https://x/9")
    b = job(title="DATA ANALYST", city="PUNE", url="https://x/9?utm_medium=mail&ref=abc#top")
    assert len(dedupe([a, b])) == 1


def test_dedupe_keeps_different_jobs_that_share_a_url():
    a = job(id="A", title="Data Analyst", url="https://x/1")
    b = job(id="B", title="Backend Engineer", url="https://x/1")
    assert [j["id"] for j in dedupe([a, b])] == ["A", "B"]


def test_dedupe_ignores_extra_spaces():
    assert len(dedupe([job(), job(company="  acme labs ", title=" data analyst")])) == 1


def test_dedupe_keeps_distinct_posts_and_first_occurrence():
    a = job(id="A", url="https://x/1")
    b = job(id="B", title="Backend Engineer", url="https://x/2")
    c = job(id="C", url="https://x/3")  # same key as A
    assert [j["id"] for j in dedupe([a, b, c])] == ["A", "B"]


# --- fresher_feed ---
def test_duplicate_rule_first_post_wins():
    # Documented choice (see NOTES.md): duplicates are removed before the fresher
    # filter, so a later fresher post that repeats an earlier senior post is dropped.
    senior = job(id="S", experience="5+ years")
    fresher = job(id="F", experience="Fresher")
    assert fresher_feed([senior, fresher]) == []
    assert [j["id"] for j in fresher_feed([fresher, senior])] == ["F"]


def test_fresher_feed_normalizes_city_and_keeps_input_unchanged():
    jobs = [job(city="bangalore")]
    assert fresher_feed(jobs)[0]["city"] == "Bengaluru"
    assert jobs[0]["city"] == "bangalore"


# --- real data ---
def test_real_data_feed():
    feed = fresher_feed(load())
    assert len(feed) == 164
    assert all(is_fresher(j) for j in feed)
    assert not any("?" in j["url"] for j in feed)
    assert {j["city"] for j in feed} <= {"Bengaluru", "Gurugram", "Hyderabad", "Mumbai",
                                         "New Delhi", "Pune", "Remote"}
    keys = [(j["company"].lower(), j["title"].lower(), j["city"]) for j in feed]
    assert len(keys) == len(set(keys))
