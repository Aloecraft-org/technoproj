"""Changelog fragments: a pull request's bullets in a file of its own, so
two pull requests touch no common line of CHANGELOG.yaml, CHANGELOG.md or
changelog.json. Folded into the newest entry when a release is prepared."""
import json, os, pathlib, shutil, subprocess, sys, tempfile

import yaml

FIXTURE = pathlib.Path(__file__).parent / "fixture"

UNRELEASED = '''schema: 1
repo: Aloecraft-org/fixture

# A comment fold must keep.
releases:
  - version: "0.3.0"
    tag: v0.3.0
    date: null
    status: unreleased
    stable: true
    mirror: false
    widget_abi: 3
    summary: |
      The next one.
    added:
      # newest first
      - Written by hand.
  - version: "0.2.0"
    tag: v0.2.0
    date: "2026-09-12"
    status: released
    stable: true
    latest: true
    mirror: true
    widget_abi: 3
    summary: |
      The fixture's second release.
    added:
      - A thing.
'''


def run(*args, root):
    return subprocess.run([sys.executable, "-m", "technoproj.changelog", *args],
                          env=dict(os.environ, TECHNO_ROOT=str(root)),
                          capture_output=True, text=True)


def tree(changelog=UNRELEASED, **frags):
    tmp = pathlib.Path(tempfile.mkdtemp())
    proj = json.loads((FIXTURE / ".technoproj").read_text())
    proj["TECHNO_CHANGELOG"]["fragments"] = "changes"
    (tmp / ".technoproj").write_text(json.dumps(proj))
    (tmp / "CHANGELOG.yaml").write_text(changelog)
    (tmp / "changes").mkdir()
    (tmp / "changes" / "README.md").write_text("not a fragment\n")
    for name, body in frags.items():
        (tmp / "changes" / (name.replace("_", "-") + ".yaml")).write_text(body)
    assert run("generate", root=tmp).returncode == 0
    return tmp


def test_generated_files_ignore_pending_fragments():
    root = tree()
    before = (root / "CHANGELOG.md").read_text()
    (root / "changes" / "7-x.yaml").write_text("fixed:\n  - A fix.\n")
    r = run("check", root=root)
    assert r.returncode == 0, r.stderr
    assert "1 fragment(s) pending" in r.stdout
    assert (root / "CHANGELOG.md").read_text() == before


def test_render_and_buildinfo_read_the_fragments():
    root = tree(n7_x="fixed:\n  - A fix.\n")
    md = run("render", "md", "--tag", "v0.3.0", root=root).stdout
    assert "### Fixed\n\n- A fix." in md


def test_bad_fragment_is_refused():
    root = tree()
    (root / "changes" / "7-x.yaml").write_text("summary: no\n")
    r = run("check", root=root)
    assert r.returncode == 1
    assert "'summary' is not a section" in r.stderr


def test_fold_keeps_comments_and_orders_newest_first():
    root = tree(**{"43-a": "added:\n  - Forty-three.\n",
                   "100-b": "added:\n  - |\n    A hundred,\n    on two lines.\n"
                            "security:\n  - Tightened.\n"})
    want = yaml.safe_load(run("render", "json", root=root).stdout)
    r = run("fold", root=root)
    assert r.returncode == 0, r.stderr
    text = (root / "CHANGELOG.yaml").read_text()
    assert "# A comment fold must keep." in text and "# newest first" in text
    entry = yaml.safe_load(text)["releases"][0]
    assert entry["added"] == ["A hundred,\non two lines.\n", "Forty-three.",
                              "Written by hand."]
    assert entry["security"] == ["Tightened."]
    assert sorted(os.listdir(root / "changes")) == ["README.md"]
    assert run("check", root=root).returncode == 0
    got = json.loads((root / "changelog.json").read_text())
    assert got["releases"][0]["notes_md"] == want["releases"][0]["notes_md"]


def test_publishing_with_fragments_pending_is_refused():
    root = tree(n7_x="fixed:\n  - A fix.\n")
    r = run("release-check", "--tag", "v0.3.0", "--publish", root=root)
    assert r.returncode == 1 and "fragments pending" in r.stderr
    # A rehearsal and a dev build go ahead.
    assert run("release-check", "--tag", "v0.3.0", root=root).returncode == 0
    assert run("release-check", "--tag", "v0.3.0-dev.4", "--publish",
               root=root).returncode == 0


def test_fragments_wait_for_the_next_entry():
    released = UNRELEASED.split("  - version: \"0.2.0\"")[0].replace(
        "0.3.0", "0.2.0").replace("date: null", 'date: "2026-09-12"').replace(
        "status: unreleased", "status: released\n    latest: true").replace(
        "mirror: false", "mirror: true")
    root = tree(released, **{"7-x": "fixed:\n  - A fix.\n"})
    assert run("check", root=root).returncode == 0
    r = run("fold", root=root)
    assert r.returncode == 1 and "add the next entry" in r.stderr
    assert (root / "changes" / "7-x.yaml").exists()


def test_off_by_default():
    with tempfile.TemporaryDirectory() as tmp:
        shutil.copytree(FIXTURE, tmp, dirs_exist_ok=True)
        os.mkdir(os.path.join(tmp, "changes"))
        pathlib.Path(tmp, "changes", "1-x.yaml").write_text("nonsense: 1\n")
        assert run("validate", root=tmp).returncode == 0
        assert run("fold", root=tmp).stdout.strip() == "nothing to fold"
