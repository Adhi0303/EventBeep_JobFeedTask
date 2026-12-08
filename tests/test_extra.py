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


def test_dedupe_same_url_with_other_tracking_params():
    a = job(title="One", url="https://x/9")
    b = job(title="Two", url="https://x/9?utm_medium=mail&ref=abc")
    assert len(dedupe([a, b])) == 1


def test_dedupe_keeps_distinct_posts_and_first_occurrence():
    a = job(id="A", url="https://x/1")
    b = job(id="B", title="Backend Engineer", url="https://x/2")
    c = job(id="C", url="https://x/3")  # same key as A
    assert [j["id"] for j in dedupe([a, b, c])] == ["A", "B"]


# --- fresher_feed ---
def test_senior_post_does_not_hide_a_fresher_post():
    senior = job(id="S", experience="5+ years", url="https://x/1")
    fresher = job(id="F", experience="Fresher", url="https://x/2")
    assert [j["id"] for j in fresher_feed([senior, fresher])] == ["F"]


def test_fresher_feed_normalizes_city_and_keeps_input_unchanged():
    jobs = [job(city="bangalore")]
    assert fresher_feed(jobs)[0]["city"] == "Bengaluru"
    assert jobs[0]["city"] == "bangalore"


# --- real data ---
def test_real_data_feed():
    feed = fresher_feed(load())
    assert len(feed) == 176
    assert all(is_fresher(j) for j in feed)
    assert not any("?" in j["url"] for j in feed)
    assert {j["city"] for j in feed} <= {"Bengaluru", "Gurugram", "Hyderabad", "Mumbai",
                                         "New Delhi", "Pune", "Remote"}
    keys = [(j["company"].lower(), j["title"].lower(), j["city"]) for j in feed]
    assert len(keys) == len(set(keys))
