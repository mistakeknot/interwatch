"""Tests for interwatch skill structure."""

from pathlib import Path

import pytest

from helpers import parse_frontmatter


SKILLS_DIR = Path(__file__).resolve().parent.parent.parent / "skills"
SKILL_DIRS = sorted(
    d for d in SKILLS_DIR.iterdir()
    if d.is_dir() and (d / "SKILL.md").exists()
)


def test_skill_count(skills_dir):
    """Total skill count matches expected value."""
    dirs = sorted(
        d for d in skills_dir.iterdir()
        if d.is_dir() and (d / "SKILL.md").exists()
    )
    assert len(dirs) == 2, (
        f"Expected 2 skills (aleph-docs + doc-watch), found {len(dirs)}: {[d.name for d in dirs]}"
    )


@pytest.mark.parametrize("skill_dir", SKILL_DIRS, ids=lambda p: p.name)
def test_skill_has_frontmatter(skill_dir):
    """Each SKILL.md has valid YAML frontmatter with 'name' and 'description'."""
    fm, _ = parse_frontmatter(skill_dir / "SKILL.md")
    assert fm is not None, f"{skill_dir.name}/SKILL.md has no frontmatter"
    assert "name" in fm, f"{skill_dir.name}/SKILL.md frontmatter missing 'name'"
    assert "description" in fm, f"{skill_dir.name}/SKILL.md frontmatter missing 'description'"


def test_doc_watch_phases_exist(skills_dir):
    """doc-watch skill has all expected phase files."""
    phases_dir = skills_dir / "doc-watch" / "phases"
    expected = ["detect.md", "assess.md", "refresh.md"]
    for name in expected:
        assert (phases_dir / name).exists(), f"Missing phase: {name}"


def test_doc_watch_references_exist(skills_dir):
    """doc-watch skill has reference files."""
    refs_dir = skills_dir / "doc-watch" / "references"
    expected = ["signals.md", "confidence-tiers.md", "watchables.md"]
    for name in expected:
        assert (refs_dir / name).exists(), f"Missing reference: {name}"


def test_aleph_docs_skill_contract(skills_dir):
    """aleph-docs stays within byte budgets, resolves all relative links, and avoids machine paths."""
    import re

    ad = skills_dir / "aleph-docs"
    full = ad / "SKILL.md"
    compact = ad / "SKILL-compact.md"
    assert full.is_file() and compact.is_file()
    full_text = full.read_text(encoding="utf-8")
    compact_text = compact.read_text(encoding="utf-8")
    assert len(full_text.encode("utf-8")) <= 6144
    assert len(compact_text.encode("utf-8")) <= 2048
    for token in ("watch", "audit", "generate", "drift-fix.sh", "interwatch:doc-watch", "interdoc:interdoc-engine", "interscribe:interscribe"):
        assert token in full_text, f"aleph-docs missing {token!r}"
    md_files = [full, compact] + sorted((ad / "references").glob("*.md"))
    for p in md_files:
        txt = p.read_text(encoding="utf-8")
        assert not re.search(r"/(?:home|Users|root)/[A-Za-z0-9._-]+/", txt), f"Machine path in {p}"
        unquoted = re.sub(r"```.*?```", "", txt, flags=re.DOTALL)
        for target in re.findall(r"\[[^\]]+\]\(([^)#]+)\)", unquoted):
            if target.startswith(("http://", "https://", "mailto:")):
                continue
            assert (p.parent / target).resolve().is_file(), f"Broken link in {p.name}: {target}"
    # Verify refresh phase and default watchables dispatch directly to interwatch:aleph-docs (no circular interdoc trip)
    refresh_md = (skills_dir / "doc-watch" / "phases" / "refresh.md").read_text(encoding="utf-8")
    assert "interwatch:aleph-docs" in refresh_md and "interdoc:interdoc" not in refresh_md
    watchables_yaml = (skills_dir.parent / "config" / "watchables.yaml").read_text(encoding="utf-8")
    assert "generator: interwatch:aleph-docs" in watchables_yaml
    assert "generator: interdoc:interdoc" not in watchables_yaml
