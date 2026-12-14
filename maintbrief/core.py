"""Core report collection and rendering for maintbrief."""

from __future__ import annotations

import json
import os
import urllib.error
import urllib.parse
import urllib.request
from datetime import datetime, timezone
from statistics import median

API = "https://api.github.com"


class GitHubError(RuntimeError):
    """Raised when the GitHub API returns a non-success response."""


class GitHubClient:
    def __init__(self, token: str | None = None, base: str = API):
        self.token = token or os.environ.get("GITHUB_TOKEN")
        self.base = base.rstrip("/")

    def get(self, path: str, params: dict | None = None):
        url = self.base + path
        if params:
            url += "?" + urllib.parse.urlencode(params)
        req = urllib.request.Request(url, headers={
            "Accept": "application/vnd.github+json",
            "User-Agent": "maintbrief/0.1",
            **({"Authorization": f"Bearer {self.token}"} if self.token else {}),
        })
        try:
            with urllib.request.urlopen(req, timeout=30) as resp:
                return json.load(resp)
        except urllib.error.HTTPError as exc:
            body = exc.read().decode("utf-8", "replace")[:200]
            raise GitHubError(f"GitHub API {exc.code} for {path}: {body}") from exc
        except urllib.error.URLError as exc:
            raise GitHubError(f"GitHub API unavailable: {exc.reason}") from exc


def _age_days(value: str | None, now: datetime) -> int | None:
    if not value:
        return None
    dt = datetime.fromisoformat(value.replace("Z", "+00:00"))
    return max(0, (now - dt).days)


def _median_gap(releases: list[dict]) -> int | None:
    dates = sorted(
        datetime.fromisoformat(r["published_at"].replace("Z", "+00:00"))
        for r in releases
        if r.get("published_at")
    )
    if len(dates) < 2:
        return None
    return round(median((b - a).days for a, b in zip(dates, dates[1:])))


def collect(client: GitHubClient, repo: str, days: int = 30) -> dict:
    now = datetime.now(timezone.utc)
    info = client.get(f"/repos/{repo}")
    pulls = client.get(f"/repos/{repo}/pulls", {"state": "open", "per_page": 100})
    issues_raw = client.get(f"/repos/{repo}/issues", {"state": "open", "per_page": 100})
    issues = [i for i in issues_raw if "pull_request" not in i]
    releases = client.get(f"/repos/{repo}/releases", {"per_page": 20})
    contributors = client.get(f"/repos/{repo}/contributors", {"per_page": 20})

    pull_rows = [{
        "number": p["number"],
        "title": p["title"],
        "age_days": _age_days(p.get("created_at"), now),
        "review_comments": p.get("review_comments", 0),
        "draft": bool(p.get("draft")),
        "author": (p.get("user") or {}).get("login"),
    } for p in pulls]

    issue_rows = [{
        "number": i["number"],
        "title": i["title"],
        "age_days": _age_days(i.get("created_at"), now),
        "labels": [l["name"] for l in i.get("labels", [])],
        "comments": i.get("comments", 0),
    } for i in issues]

    return {
        "repo": repo,
        "collected_at": now.isoformat(timespec="seconds"),
        "window_days": days,
        "snapshot": {
            "stars": info.get("stargazers_count", 0),
            "forks": info.get("forks_count", 0),
            "open_issues": info.get("open_issues_count", 0),
            "default_branch": info.get("default_branch"),
            "pushed_at": info.get("pushed_at"),
            "license": (info.get("license") or {}).get("spdx_id"),
        },
        "pulls": pull_rows,
        "issues": issue_rows,
        "releases": [{
            "tag": r.get("tag_name"),
            "published_at": r.get("published_at"),
            "prerelease": bool(r.get("prerelease")),
        } for r in releases],
        "contributors": [{
            "login": c.get("login"),
            "contributions": c.get("contributions", 0),
        } for c in contributors],
        "median_release_gap_days": _median_gap(releases),
    }


def render(data: dict) -> str:
    pulls = data["pulls"]
    issues = data["issues"]
    stale_prs = [p for p in pulls if (p["age_days"] or 0) > data["window_days"]]
    unreviewed = [p for p in pulls if p["review_comments"] == 0 and not p["draft"]]
    unlabeled = [i for i in issues if not i["labels"]]
    stale_issues = [i for i in issues if (i["age_days"] or 0) > data["window_days"]]
    snap = data["snapshot"]
    lines = [
        f"# Maintainer brief: {data['repo']}",
        "",
        f"Generated {data['collected_at']} · window {data['window_days']} days",
        "",
        "## Snapshot",
        f"- {snap['stars']:,} stars, {snap['forks']:,} forks, {snap['open_issues']} open issues/PRs",
        f"- Default branch: {snap['default_branch']}; last push: {snap['pushed_at'] or 'unknown'}",
        f"- License: {snap['license'] or 'not declared'}",
        "",
        "## Review queue",
        f"- {len(pulls)} open PRs; {len(unreviewed)} without review; {len(stale_prs)} older than {data['window_days']} days",
    ]
    for p in sorted(pulls, key=lambda x: x["age_days"] or 0, reverse=True)[:5]:
        lines.append(f"- #{p['number']} {p['title']} ({p['age_days']}d, {p['review_comments']} review comments)")
    lines += ["", "## Issue triage", f"- {len(issues)} open issues; {len(unlabeled)} unlabeled; {len(stale_issues)} older than {data['window_days']} days"]
    for i in sorted(issues, key=lambda x: x["age_days"] or 0, reverse=True)[:5]:
        lines.append(f"- #{i['number']} {i['title']} ({i['age_days']}d)")
    lines += ["", "## Releases", f"- {len(data['releases'])} recent releases; median gap: {data['median_release_gap_days'] or 'n/a'} days"]
    if data["releases"]:
        latest = data["releases"][0]
        lines.append(f"- Latest: {latest['tag']} on {latest['published_at']}")
    lines += ["", "## Contributors", *[f"- {c['login']}: {c['contributions']} commits" for c in data["contributors"][:5]]]
    lines += ["", "## Next actions"]
    if unreviewed:
        lines.append(f"- Review the {len(unreviewed)} unreviewed PRs first.")
    if unlabeled:
        lines.append(f"- Label or close the {len(unlabeled)} unlabeled issues.")
    if stale_prs:
        lines.append(f"- Triage the {len(stale_prs)} PRs older than {data['window_days']} days.")
    if not (unreviewed or unlabeled or stale_prs):
        lines.append("- Queue is clear; consider a release or documentation pass.")
    return "\n".join(lines) + "\n"
