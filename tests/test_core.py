from datetime import datetime, timezone

from maintbrief.core import _median_gap, render


def _data():
    return {
        "repo": "acme/widget",
        "collected_at": "2026-12-14T12:00:00+00:00",
        "window_days": 30,
        "snapshot": {"stars": 120, "forks": 9, "open_issues": 4, "default_branch": "main", "pushed_at": "2026-12-13T10:00:00Z", "license": "MIT"},
        "pulls": [
            {"number": 7, "title": "Add parser", "age_days": 42, "review_comments": 0, "draft": False},
            {"number": 8, "title": "Fix docs", "age_days": 2, "review_comments": 3, "draft": False},
        ],
        "issues": [
            {"number": 3, "title": "Crash on empty input", "age_days": 61, "labels": [], "comments": 1},
            {"number": 4, "title": "Typo", "age_days": 1, "labels": ["docs"], "comments": 0},
        ],
        "releases": [{"tag": "v1.2.0", "published_at": "2026-11-01T00:00:00Z", "prerelease": False}],
        "contributors": [{"login": "alice", "contributions": 40}, {"login": "bob", "contributions": 8}],
        "median_release_gap_days": None,
    }


def test_render_contains_key_sections_and_actions():
    text = render(_data())
    assert "# Maintainer brief: acme/widget" in text
    assert "1 without review" in text
    assert "1 unlabeled" in text
    assert "Review the 1 unreviewed PRs first." in text


def test_median_gap_returns_none_for_single_release():
    assert _median_gap([{"published_at": "2026-01-01T00:00:00Z"}]) is None
