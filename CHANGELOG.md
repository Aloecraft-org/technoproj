# Changelog

All notable changes to technoproj are recorded here.

Generated from `CHANGELOG.yaml`, which is the source of truth --
edit that file, then run `technoproj-changelog generate`.

The format follows [Keep a Changelog](https://keepachangelog.com/en/1.1.0/).

## [0.5.0] - unreleased

`v0.5.0`

A question an operator queues for its owner can now also reach a
repository the owner trusts to answer it, so a question an earlier
owner decision already settles stops waiting on the owner.

### Added

- Changelog fragments, opt-in with `TECHNO_CHANGELOG.fragments`: a
  pull request adds its bullets as `changes/<pr>-<slug>.yaml`
  instead of editing `CHANGELOG.yaml`, so two pull requests touch no
  common line of it or of the generated files. `technoproj-changelog
  fold` writes them into the newest unreleased entry, comments kept,
  and regenerates; `render`, `buildinfo` and dev builds read them
  pending; publishing with fragments pending is refused.
- An optional `escalate` in the `dispatch` block of `sources.yaml`:
  the dispatch name that receives a copy of each new queue question.
  `technoproj lockstep check` accepts it unset or as a name.
- `technoproj ci check`: every workflow a pull request triggers runs
  once per commit. It fails when `on.push.branches` names anything
  but `main` or `master` (or is missing) beside `pull_request`, and
  when there is no `concurrency` group that cancels a superseded
  run. doc/STANDARD.md, "CI triggers", has the shape to copy.
- `script/release-commit.sh [COMMIT]`, placed by `technoproj sync` and
  held by `technoproj check`: exit 0 when COMMIT is the commit a
  production release is cut from, 3 when it is not. It reads the
  committed `changelog.json` and needs only git and jq. `technoproj
  release release-commit` is the same rule, read from CHANGELOG.yaml.
- `technoproj ci check` fails a workflow that cuts dev tags
  (`script/dev-tag.sh`, `make dev-tag`, or `technoproj release
  dev-tag` without `--if-changed`) on `push` or `schedule` with no
  release-commit guard. doc/STANDARD.md, "A release commit is not a
  dev build", has the guard to copy.

### Changed

- The run log is a directory: one file per run,
  `.claude/log/YYYY-MM-DD-slug.md`, so two open runs no longer
  conflict at the end of one shared `.claude/log.md`. `operating.md`
  steps 1 and 4, the scaffold's `authority.yaml` and
  `.claude/log/README.md` say so, and `technoproj lockstep check`
  requires `.claude/log/README.md` in place of `.claude/log.md`.
- `technoproj release dev-tag --if-changed` prints nothing and exits
  3 on a release commit, so the merge of a release-prep pull request
  no longer gets a dev tag on the commit the real release is
  building. The shared `release-preflight.yml` cuts dev builds this
  way, so every caller gets the fix with no change.
- `technoproj check` also fails when `script/release-commit.sh` is
  missing or has drifted. Run `technoproj sync` when moving the pin.
- technoproj's own CI runs on pushes to `main` and on pull requests,
  no longer on every branch push as well, and cancels a superseded
  pull request run.
- `operating.md` step 7: with `dispatch.escalate` set, queueing a
  question for the owner also appends a dispatch to that name asking
  the same question and linking the queue item. Step 2: a queue item
  counts as answered when an inbox item has `Re:` naming it and an
  Approval link to owner text that settles it; the operator copies
  the link under Answer when it applies the item.
- `lockstep.md` gains a References section. Every reference to a
  queue item, dispatch item, ledger entry or roadmap iteration names its repository,
  because ids repeat across repositories. Anything the owner reads
  links the referenced line at a full commit sha and says whether
  that is `main` or an open pull request's head, so an item that
  exists only on a pull request is not looked for on `main`.
- `ALIGNMENT.md` §7: a project deployed on a second architecture also
  builds that platform in a dev build, cross-compiled if it must be,
  named in its release workflow beside the first. Wasm and the slow
  suites stay skipped.

### Upgrading

**Move the run log.** `technoproj lockstep check` requires
`.claude/log/README.md` and no longer `.claude/log.md`. Run
`technoproj lockstep sync` to place the new shared rules and
`technoproj lockstep init` to place the README; keep the old
`.claude/log.md` as history or move its entries into the directory.
In `doc/lockstep/authority.yaml`, the self_merge condition about
`.claude/log.md` becomes the scaffold's line about `.claude/log/`.


## [0.4.1] - 2026-10-03

`v0.4.1`

Four fixes to the shared release workflows, found by moving aloelite
and dirt-launcher onto them. One changes the contract a caller writes
against: a caller from another repository now passes `technoproj:`
to the preflight job, equal to its `uses:` pin.

### Changed

- `lockstep.md` asks every pull request that changes a file in
  `doc/lockstep/` to link each changed file at the pull request's head
  commit, and every self_merge commit to one to be linked the same way
  in the run's reply. A link to `main` shows whatever lands next; a
  link at the commit shows the owner the revision they are merging.
  Each repository picks it up with `technoproj lockstep sync`.

### Fixed

- A rehearsal with no tag -- a dispatch with `publish` off, or a
  caller's self-test push -- still failed in `release-preflight.yml`
  after 0.4.0 fixed its gate. Rendering the notes called
  `technoproj-changelog buildinfo` with an empty `--tag`, which it
  refuses, and `render md` printed the whole changelog. The render
  step now uses the entry the gate checked, `technoproj-changelog
  newest`.
- `release-publish.yml` handed every tag it released to the registry
  workflow, `-dev.<n>` builds included. A dev build reaches no registry
  (`ALIGNMENT.md` §7), and the tree a dev tag names still carries the
  release's own version, so a registry workflow that builds it would
  upload a final -- immutably, on PyPI. A dev tag is no longer handed
  over. A registry workflow should still refuse one itself.
- BUILDINFO.txt's `branch` line took the first branch containing the
  commit. A released commit is on the default branch and on the
  branch it was developed on, and `git branch -r` lists them
  alphabetically, so it named a feature branch -- the bug
  `ALIGNMENT.md` §5 records from aloeschema's v0.3.0, reintroduced in
  the workflow written to end it. Preflight now prefers the default
  branch among the candidates.
- `release-preflight.yml` installed the engine from the caller's own
  commit. It meant to install from `job_workflow_sha`, the commit the
  workflow was read from, and fell back to `github.sha` when that was
  empty; it is empty for a call from another repository too, so
  dirt-launcher's rehearsal at `@v0.4.0` tried to `pip install`
  technoproj at a dirt-launcher commit. `github.sha` is now used only
  in technoproj itself. Every other caller passes `technoproj:` with
  the same tag as its `uses:` pin, `technoproj release check-workflow`
  fails a caller that does not, and the install step says so instead
  of installing something else.


## [0.4.0] - 2026-10-03

`v0.4.0`

Repositories that run the lockstep layout can now ask each other for
work without writing to each other. An operator that needed something
from another repository had two options before: write there directly,
which its authority sorts as approve_first, or ask the owner to carry
the message. Each repository now has an outbox, and a router delivers
what is in it.

It also carries the two first-release fixes 0.3.0 shipped without,
which were never cut as 0.3.1 on their own.

### Added

- `doc/lockstep/dispatch.md`, an append-only outbox. An item is
  `## D-001 To: name. Title` followed by `Why:`, `Ask:`, `Approval:`
  and `Re:`. A new item rides the self_merge lane like a new queue
  item; past items are never edited, and a reply is a new item in the
  replying repository with `Re:` naming the one it answers.
- A `dispatch` block in `sources.yaml`: the name other repositories
  address this one by, the outbox path, and the inbox, which is either
  `{repo, path}` in a router or `issues` so a public repository names
  no private router.

### Changed

- `operating.md` reads the dispatch inbox every run and acts on each
  item or queues it for the owner, then replies. A new rule forbids
  writing another repository to get work done there, and says a
  dispatch carries the owner's word only through its `Approval:` link.
  `lockstep.md` counts a new dispatch item, beside a new queue item, as
  a request rather than agreed truth.
- `technoproj lockstep check` requires the dispatch block and the
  outbox, and reads every item's header, numbering and fields. A
  repository placed under 0.3.0 fails it until it runs `init` (which
  places `dispatch.md`), adds the block, and syncs the shared rules;
  `doc/LOCKSTEP-MIGRATION.md` step 7 says how.

### Fixed

- A project that has not released yet could not pass `validate`:
  exactly one entry had to carry `latest: true`, and that entry had to
  be released, so a first entry that was honestly `unreleased` failed
  every gate, preflight and dev builds included. diluvium-lab and
  dirt-launcher both hit it. Zero `latest` entries is now right until
  the first entry is released, and exactly one after; `latest` exits
  non-zero when there is none rather than raising.
- A rehearsal dispatched with no tag was checked against `latest`,
  where the preflight's own comment promised the newest entry: it
  rehearsed the last release rather than the one in progress, and
  before a first release it had nothing to check at all. It now uses
  the new `technoproj-changelog newest`.


## [0.3.0] - 2026-10-02

`v0.3.0`

One release process, shared rather than described. The version scheme
was standardised and the changelog engine was shared, and the step
that actually ships was still seven different procedures -- so cutting
a release meant relearning the repository first.

Two reusable workflows now carry the halves that were never meant to
differ: which tag is being released and whether this run publishes,
and BUILDINFO.txt, SHA256SUMS.txt, the notes and the release itself.
A consuming repository keeps only its build jobs.

The four `release.yml` files this replaces disagreed on the release's
own identity, not on how to build. aloelite had no `tag` input and
required the tag to exist; dollup and diluvium-drt had one and refused
a tag that existed; diluvium spelled tags a third way. The same tag was
releasable in one repository and rejected in the next, and a run that
died of infrastructure could be re-run in one and needed a fresh
version number in another. It is settled one way here: an existing tag
is a re-run and the release is updated in place, unless it points at a
different commit than the one being built.

### Added

- `.github/workflows/release-preflight.yml` and
  `release-publish.yml`, called by a consuming repository's own
  `release.yml`. They install the engine from the commit they were
  themselves read from (`github.job_workflow_sha`), so the tool and
  the workflow are one version by construction and a repository has
  one pin to keep, not two.
- `technoproj lockstep` -- `init`, `sync` and `check` -- and
  `doc/LOCKSTEP.md`: the operating layout for a repository an agent
  operates (`.claude/` rules and log,
  `doc/lockstep/` as the agreed truth, `authority.yaml` with its
  self-merge lane). The three shared rules are placed and checked
  byte for byte like `version.mk`, because the hand copies of
  `human-surfaces.md` in three repositories had already drifted into
  two generations. `check` also refuses a self-merge lane that
  reaches the rules or `authority.yaml`.
- `technoproj release` -- `plan`, `preflight`, `doctor`,
  `check-workflow` and `cut`. `preflight` runs every gate CI runs, on
  a workstation, so a release that would fail does so in seconds
  rather than ten minutes into a build.
- `TECHNO_RELEASE` in `.technoproj`: the workflow's file name, the
  release title, the artifact pattern, and the registry leg. Every
  field has a default, so most repositories declare three lines.
- `technoproj-changelog buildinfo --tag`, the entry's compatibility
  facts as `key: value` lines. dollup grew this in its fork, aloelite
  wrote it again in shell and diluvium-drt a third time; the release
  page and BUILDINFO.txt now come from one renderer and cannot
  disagree.
- `doc/STANDARD.md`, the document a project is pointed at: the
  changelog schema and the release action in one place. Every example
  in it is extracted and run against the engine by
  `tests/test_doc_examples.py` -- the entry validates, its `stamps`
  example is shown failing when the file disagrees, the caller passes
  `check-workflow`, and the version it tells a project to pin is
  checked against this package's own. Documentation is checked rather
  than trusted, for the same reason `version.mk` is.
  It carries the whole of it -- the changelog schema, the release
  action, how to cut one, and the adoption checklist -- and is
  vendored byte-identical, like `ALIGNMENT.md`, so "how do I release
  this project" has one answer everywhere.

### Changed

- `release-check` now prints `dev=` for every tag, not only where a
  caller worked it out for itself, and resolves a `-dev.<n>` tag
  against the newest entry rather than demanding one of its own. It
  refuses a dev tag whose `X.Y.Z` the changelog has not reached: that
  is a mis-stamped tree, not a release.

### Fixed

- `technoproj release doctor` reports the `contents: none` trap:
  naming any permission drops every unnamed one, so a job asking only
  for `id-token: write` has no `contents` at all. Four repositories
  are sitting on it. It is harmless while such a job only uploads to a
  registry, and the first checkout or release step added to it fails
  with a 403 that reads like an organisation policy problem.
- Fix #6: adopting the standard would have switched PyPI and npm
  publishing off, silently, in all three repositories that have a
  registry leg. The publish job creates the tag with `GITHUB_TOKEN`
  and GitHub starts no workflow run from an event that token created,
  so a `publish.yml` triggered `on: push: tags:` never fires -- the
  release appears, the assets upload, and only the registry still
  serving the previous version says anything went wrong. The release
  now hands the tag over by `workflow_dispatch`, which is the
  documented exception to that guard and the same conclusion
  aloelite's nightly.yml already reached. `check-workflow` refuses a
  declared registry leg that is not wired for it, so the combination
  cannot be adopted by accident.
- Fix #6: `preflight` refuses to publish when `doc/STANDARD.md` pins a
  technoproj version other than the one being released. The document
  tells every project which version to install, and a pin at a tag
  that does not exist fails the install outright -- which is what it
  was doing, and nothing in the tree could see it.
- A merge to the default branch cuts a `-dev.<n>` build, where a
  repository declares `dev_builds`. This is the part that takes people
  out of the loop: the four release commands each need something from
  whoever runs them -- a session scoped to that repository,
  `actions: write`, the right to push `refs/tags/*` -- and which of
  those you have is invisible until it fails. A merge needs none of
  them. The run is already going, so there is no ref for anyone to
  push and no dispatch to be refused, and the tag is created at the end
  by the publish leg with the `contents: write` the repository grants
  itself.

  Safe on every merge because of what a dev build is: no changelog
  entry ever, so no mirror can carry it; always a prerelease; and
  pruned by `keep-dev` once newer ones exist, their tags kept so a
  number names one build forever. Only the default branch cuts one, so
  a caller that watches `**` to self-test still publishes nothing from
  a feature branch. The real release is unchanged and still deliberate.
- `technoproj release dev-tag`, the allocation that was `make dev-tag`
  in the shared version.mk and 36 lines of `script/dev-tag.sh` in
  diluvium-drt. Verified identical to both on drt's real tags and on
  the `dev.104` case the dot in `-dev.N` exists to get right. The make
  target stays, because `make` must work with no virtualenv.
- Pruning superseded dev releases moved into the shared publish leg
  from aloelite's nightly, as `keep-dev`.
- Fix #10: re-publishing an existing tag could fail at the last step
  with "403 Resource not accessible by integration", on a token that
  had `contents: write` and no ruleset in the way. The publish leg
  passed `target_commitish` unconditionally, which makes GitHub
  attempt a tag-ref write, and a churned ref refuses it. It is now
  passed only when the run creates the tag; an existing tag is only
  associated with the release.
- Fix #7: `technoproj release doctor` called the dispatch route OPEN
  for a deleted workflow. GitHub keeps answering 200 for a deleted
  workflow's old filename, with `state: deleted` in a body nothing
  read. Only `state: active` is an open route now; deleted and
  disabled workflows are reported BLOCKED with what to do.

### Known issues

- The hand-off is read off the recursion guard's documented behaviour
  and the token `action-gh-release` uses, plus aloelite's working
  nightly, not off a release cut to prove it end to end. Worth one
  throwaway repository before the three registry repos are rewired.
- Adoption is per repository and none has landed yet; `technoproj
  release doctor` lists what each one is missing. diluvium needs its
  `TECHNO_CHANGELOG` block before any of this applies to it, and its
  `v5.5.1_buildN` tags are not the standard scheme.


## [0.2.0] - 2026-09-12

`v0.2.0`

The status board's collector ships inside the package, so a host gets
it by installing technoproj rather than by a second copy rsynced into
the fleet.

0.1.0 could not do this: it has no `technoproj/status.py`, so an
install pinned at that tag resolves `-m technoproj.status` to nothing.
Any host deploying the board needs this version or later.

### Added

- `technoproj-status-collect`, and `technoproj.status` as a module, so
  the collector can be run either way.
- `technoproj/profiles/` as package data -- one copy, read by the
  installed collector and by `status/build.sh` alike.

### Changed

- `status/collect.py` is now a three-line shim onto the package, kept
  so `status/` still runs straight from a checkout.


## [0.1.0] - 2026-09-12

`v0.1.0`

One changelog engine and one `version.mk`, with everything
repository-specific declared in that repository's `.technoproj`
rather than forked into a copy.

Verified against the three repositories it replaces: from its
declaration alone the engine reproduces diluvium's and DRT's
committed `changelog.json` byte for byte, and all three
`CHANGELOG.md` files identically but for one intended line.

### Added

- `technoproj-changelog`, argument-for-argument compatible with the
  `script/changelog.py` it replaces.
- `technoproj sync` / `check`, which place `script/version.mk` and
  fail when the copy has drifted. The fragment cannot travel as an
  installed command because `make` must read it with no network and
  no virtualenv active, so the copy is checked rather than trusted.
- `technoproj dollup-manifest`, which builds a dollup package from a
  `TECHNO_DOLLUP` declaration: hashes computed rather than typed, and
  a `source` block recording repo, commit and ref. A dirty tree is
  refused rather than recorded quietly.
- `technoproj show`, the version in every spelling it has.
- `status/`, an activity, build and release board on the site
  contract, with collection-time profile filtering and a public
  profile that omits rather than hides.
