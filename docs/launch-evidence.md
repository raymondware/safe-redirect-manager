# Safe Redirect Manager launch evidence

This file describes the launch-trust evidence added for the Raymondware fork. It is review evidence only. It is not a release approval and not approval to tag, publish, update WordPress.org, announce, or treat the fork as production-maintained again.

## What the PR evidence covers

The `Launch evidence` GitHub Actions workflow runs on pull requests to `master` and checks two lightweight surfaces:

1. `python3 tools/validate-launch-evidence.py`
   - verifies the main plugin header still names `Safe Redirect Manager`, version `1.9.2`, text domain `safe-redirect-manager`, and GPLv2-or-later license;
   - verifies `readme.txt` still has WordPress plugin metadata and a changelog section for version `1.9.2`;
   - verifies the public README links this evidence document;
   - verifies the workflow keeps release/publication gates explicit;
   - verifies all tracked PHP files outside `vendor/` start with `<?php`.
2. PHP syntax linting with `php -l` across tracked PHP files outside `vendor/`.

This gives reviewers a deterministic, dependency-light package sanity check even when the legacy WordPress/PHPUnit suite is not provisioned.

## What remains outside this PR

The old Travis configuration documents the historical full test path: Composer install, WordPress test database bootstrap, PHPUnit, and PHPCS. That legacy WordPress/PHPUnit suite needs a maintained WordPress test environment before it can be treated as current release evidence.

No tag, GitHub Release, WordPress.org publish, homepage/demo update, branch protection change, install-smoke transcript, public announcement, or external communication is authorized by this PR.

## Release evidence still needed after merge

Before any public release or WordPress.org-facing maintenance claim, capture:

- a clean WordPress plugin install smoke transcript on a disposable local WordPress site;
- at least one redirect creation and redirect-hit smoke with status/header evidence;
- a decision on whether to revive the legacy PHPUnit/PHPCS stack or replace it with a current maintained WordPress plugin test harness;
- a release/tag decision from Ray.
