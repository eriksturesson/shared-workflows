# Workflow release and dependency policy

## Versioning

Version shared workflow contracts with semantic releases: v1.0.0, v1.1.0, v1.1.1, v2.0.0, etc. Major versions v1, v2, v3 indicate incompatible contract changes; minor versions add backward-compatible capabilities; patches fix defects. Document input defaults, outputs, required permissions, runner policy and migration notes. Keep old supported contracts available until callers migrate. Use immutable releases and protect release tags where supported; never overwrite a release.

Consumers pin the reviewed full Git commit SHA (with a comment indicating v1.0.0), not a mutable branch or major-version alias. A human-readable v1 alias may document the major series, but is not a trusted consumer pin. Dependency bots open upgrade PRs referencing the next reviewed version; test first. No uncontrolled fleet-wide upgrades.

## Allowlist

Deny unreviewed external executable Actions and reusable workflows. Prefer exact approved action repository/path references, not broad organization wildcards. Candidate sources: GitHub's official actions, Docker's official Actions, selected vendor-supported components as independently reviewed, and our own approved workflow refs. A Marketplace verified badge alone is not enough. Each candidate requires maintainer/provenance check, license, code review, dependency/transitive review, full commit SHA (or immutable lock mechanism for actions with verified support), least permissions, and a tested purpose. Do not use wildcard runner inputs or arbitrary scripts passed via workflow inputs.

Maintain a machine-readable allowlist of exact repository/path and SHA, version, review evidence and scope. Verify direct and transitive refs, including composite actions, reusable workflows (pin at each caller), containers and downloaded executable tools. A deny-by-default validation gate should fail on unknown or unresolved refs; do not silently approve new upstream versions. Pin tool images by digest and validate checksums/signatures where applicable.

GitHub Settings > Actions > General: review allowed actions and reusable workflows; allow only selected dependencies as supported. Avoid blanket verified-creator allowance. Use full-SHA requirements where supported. Repository owner's own actions may be a platform-level group; enforce exact refs and scope additionally via CI validation. No unknown third-party workflow running merely because it exists.

## Security scanning

Design an independent security validation workflow: actionlint/semantic workflow lint, pinned-dependency and allowlist validation, secret detection, dependency vulnerabilities, container image scans, permission/trigger/runner checks, Helm manifest/config validation. Select approved tools, not arbitrary Marketplace workflows. Make it read-only by default and separate publish/deploy credentials. Never run untrusted PR code on trusted private runners.

## Status

Enforced in production as of 2026-12-21:
- Immutable releases `v1.0.0` and `v1.1.0` published on GitHub (`immutable: true`).
- Active branch ruleset (`Protect default branch`) enforces required CI checks (`reference-policy.yml`, `smoke.yml`).
- Fail-closed direct-reference auditor (`tools/audit_workflow_refs.py`) enforces exact 40-char SHA allowlist, approved static hosted runner labels, explicit top-level `permissions:` mappings, and forbids `pull_request_target`.
- Official vendor Actions catalog and private trust-boundary controls are tracked in `eriksturesson/shared-workflows-private`.

Sources:
- https://docs.github.com/en/repositories/managing-your-repositorys-settings-and-features/enabling-features-for-your-repository/managing-github-actions-settings-for-a-repository
- https://docs.github.com/en/actions/concepts/security/workflow-dependency-lockfiles
- https://docs.github.com/en/code-security/concepts/supply-chain-security/immutable-releases
- https://docs.docker.com/build/ci/github-actions


---
### AI attribution
**Last AI action:** Created
**Agent:** ChatGPT
**Model:** not exposed
**Runtime:** ChatGPT
**Via:** GitHub
**Workflow:** n/a
**Run:** not exposed
**Timestamp:** 2026-12-21 (Europe/Stockholm)
