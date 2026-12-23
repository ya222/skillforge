"""The skills this repository ships, rendered through real configurations."""

from __future__ import annotations

import shutil

from tests.conftest import REPO_ROOT, make_config, rendered
from tests.test_render import build_and_write


def seeded(repo):
    shutil.copytree(REPO_ROOT / "skills", repo / "skills")
    return repo


def test_eli5_defaults_render_the_artifact_variant(repo):
    seeded(repo)
    make_config(repo, skills=[{"from": "./skills/eli5"}], targets={})
    build_and_write(repo)
    output = rendered(repo, "sf-eli5")
    assert "anthropics/claude-plugins-community" in output
    assert "Explain like I'm a 5 year old" in output
    assert "No more than 300 words" in output
    assert "mermaid" not in output
    assert "## The artifact" in output
    assert "## The markdown" not in output


def test_a_markdown_project_drops_the_artifact_section(repo):
    seeded(repo)
    make_config(
        repo,
        shared_params={"audience": "an on-call engineer", "medium": "markdown"},
        skills=[{"from": "./skills/eli5", "params": {"max_words": 120}}],
        targets={},
    )
    build_and_write(repo)
    output = rendered(repo, "sf-eli5")
    assert "Explain like I'm an on-call engineer" in output
    assert "No more than 120 words" in output
    assert "## The markdown" in output
    assert "mermaid" in output
    assert "## The artifact" not in output


def test_a_consumer_can_extend_a_shipped_skill_through_its_anchors(repo):
    seeded(repo)
    make_config(
        repo,
        skills=[
            {
                "from": "./skills/eli5",
                "patches": [
                    {
                        "point": "after-intro",
                        "op": "insert",
                        "content": "> Name the real service, never a stand-in.",
                    },
                    {"block": "rules", "op": "append", "content": "- Link the runbook"},
                ],
            }
        ],
        targets={},
    )
    build_and_write(repo)
    output = rendered(repo, "sf-eli5")
    assert "> Name the real service, never a stand-in." in output
    assert output.index("Topic: $ARGUMENTS") < output.index("> Name the real service")
    assert output.index("> Name the real service") < output.index("## Rules")
    assert "- Link the runbook" in output
    assert "<!-- skillforge" not in output


def test_eli12_defaults_use_the_real_name_rule_and_a_higher_word_cap(repo):
    seeded(repo)
    make_config(repo, skills=[{"from": "./skills/eli12"}], targets={})
    build_and_write(repo)
    output = rendered(repo, "sf-eli12")
    assert "Explain like I'm a curious 12 year old" in output
    assert "No more than 1000 words" in output
    assert "mermaid" not in output
    assert "Use the real name for things" in output
    assert "## The artifact" in output
    assert "## The markdown" not in output


def test_isometric_system_map_renders(repo):
    seeded(repo)
    make_config(repo, skills=[{"from": "./skills/isometric-system-map"}], targets={})
    build_and_write(repo)
    output = rendered(repo, "sf-isometric-system-map")
    assert "Cite files." in output
    assert "HTML artifact" in output


def test_dev_style_renders_without_params_or_anchors(repo):
    seeded(repo)
    make_config(repo, skills=[{"from": "./skills/dev-style"}], targets={})
    build_and_write(repo)
    output = rendered(repo, "sf-dev-style")
    assert "## Procedures" in output
    assert "developers.google.com/style" in output
    assert "<!-- skillforge" not in output


def test_handoff_renders_with_its_passthrough_frontmatter(repo):
    seeded(repo)
    make_config(repo, skills=[{"from": "./skills/handoff"}], targets={})
    build_and_write(repo)
    output = rendered(repo, "sf-handoff")
    assert "argument-hint: What will the next session be used for?" in output
    assert "disable-model-invocation: true" in output
    assert "## What goes in" in output


def test_grill_me_renders_the_grilling_rounds(repo):
    seeded(repo)
    make_config(repo, skills=[{"from": "./skills/grill-me"}], targets={})
    build_and_write(repo)
    output = rendered(repo, "sf-grill-me")
    assert "disable-model-invocation: true" in output
    assert "**frontier**" in output


def test_frontend_design_and_skill_creator_keep_their_bundled_files(repo):
    seeded(repo)
    make_config(
        repo,
        skills=[{"from": "./skills/frontend-design"}, {"from": "./skills/skill-creator"}],
        targets={},
    )
    build_and_write(repo)
    assert "Apache License" in (repo / ".agents/skills/sf-frontend-design/LICENSE.txt").read_text()
    assert (repo / ".agents/skills/sf-skill-creator/scripts/run_eval.py").is_file()
    assert (repo / ".agents/skills/sf-skill-creator/agents/grader.md").is_file()
    assert "## Description Optimization" in rendered(repo, "sf-skill-creator")


def test_architecture_skills_render_with_their_references(repo):
    seeded(repo)
    make_config(
        repo,
        skills=[{"from": "./skills/architecture-designer"}, {"from": "./skills/architect-review"}],
        targets={},
    )
    build_and_write(repo)
    assert (repo / ".agents/skills/sf-architecture-designer/references/adr-template.md").is_file()
    assert "## Core Workflow" in rendered(repo, "sf-architecture-designer")
    assert "## Response Approach" in rendered(repo, "sf-architect-review")


def test_the_taste_skills_share_one_configurable_canvas_folder(repo):
    seeded(repo)
    make_config(
        repo,
        shared_params={"output_dir": "design/canvases"},
        skills=[{"from": "./skills/extract-taste"}, {"from": "./skills/refine-taste"}],
        targets={},
    )
    build_and_write(repo)
    for name in ("sf-extract-taste", "sf-refine-taste"):
        output = rendered(repo, name)
        assert "design/canvases/<slug>/index.html" in output
        assert "canvas already in taste/" not in output
        assert "`taste/" not in output
    # refine-taste runs extract-taste's files from the folder rendered beside it
    refine = repo / ".agents/skills/sf-refine-taste"
    assert "<this folder>/../sf-extract-taste" in rendered(repo, "sf-refine-taste")
    for file in ("measure.mjs", "canvas/canvas.js", "canvas/annotate.js"):
        assert (refine / "../sf-extract-taste" / file).is_file()
