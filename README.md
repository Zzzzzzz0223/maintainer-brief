# maintbrief

A small, dependency-free maintainer report for GitHub repositories.

`maintbrief` turns the public GitHub API into a short weekly brief: repository
snapshot, review queue, stale issues, release cadence, and contributor activity.
It is designed for maintainers who want a quick operational summary before a
triage session, without installing a dashboard.

## Install

```bash
python -m pip install -e .
```

## Use

```bash
export GITHUB_TOKEN=ghp_...
maintbrief --repo owner/project
maintbrief --repo owner/project --days 14 --json
```

Without a token the public API still works, subject to GitHub's anonymous rate
limit. The token only needs read access to public repositories.

Example output:

```text
# Maintainer brief: owner/project

## Snapshot
- 12,340 stars, 840 forks, 27 open issues, 9 open pull requests
- Default branch: main; pushed 2026-12-13

## Review queue
- 9 open PRs; oldest 41 days; 3 have no review
- 4 PRs touch tests, 2 touch CI

## Issue triage
- 27 open issues; 8 unlabeled; 11 older than 30 days

## Releases
- 14 releases; latest v2.4.0 on 2026-11-02
- Median gap: 28 days

## Next actions
- Review the 3 unreviewed PRs first.
- Label or close the 8 unlabeled issues.
```

## Toolbox

The same install also provides two smaller maintainer tools:

### repo-guard

Audit a repository before a release or an open-source application:

```bash
repo-guard .
repo-guard . --json
```

It checks for README, LICENSE, CONTRIBUTING, SECURITY, the main README
sections, tests, and CI configuration, then exits non-zero when required files
are missing.

### release-notes

Turn conventional commits into Markdown release notes:

```bash
release-notes --from v0.1.0 --version v0.2.0
```

`feat:`, `fix:`, `perf:`, and related prefixes are grouped into Added,
Fixed, Performance, and other sections.

## Development

```bash
python -m pytest
python -m maintbrief --help
```

## License

MIT
