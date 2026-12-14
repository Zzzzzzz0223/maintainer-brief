from maintbrief.release_notes import group_commits, render
from maintbrief.repo_guard import check_repository


def test_repo_guard_flags_missing_files(tmp_path):
    (tmp_path / "README.md").write_text("# Demo\n\n## Install\n## Usage\n## License\n", encoding="utf-8")
    checks = check_repository(tmp_path)
    missing = {c["check"] for c in checks if not c["ok"]}
    assert "LICENSE" in missing
    assert "README:install" not in missing


def test_release_notes_groups_conventional_commits():
    groups = group_commits(["feat: add parser", "fix: handle empty input", "docs: explain install", "random message"])
    text = render(groups, "v0.2.0")
    assert "## v0.2.0" in text
    assert "### Added\n- add parser" in text
    assert "### Fixed\n- handle empty input" in text
    assert "random message" not in text
