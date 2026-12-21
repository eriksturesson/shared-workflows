# Direct workflow reference auditor

Initial implementation of a deliberately narrow, deny-by-default direct-reference audit. Tool reads workflow jobs, steps and local composite actions, follows local reusable workflows/actions relative to the repo, creates JSON inventory and fails on unknown, unpinned, unresolved or invalid direct uses and on unapproved public runner labels. Duplicate YAML keys and non-composite local actions are rejected.

Run in a prepared environment with the pinned PyYAML dependency:
```sh
python -m unittest discover -s tests -v
python tools/audit_workflow_refs.py --root . --policy policy/allowed-references.json
```

Ten local unit tests passed (allowed, unknown, moving tag, self-hosted, dynamic runner, duplicate YAML key, unapproved reusable workflow, nested local composite, missing target and local reusable). The candidate allowlist contains official GitHub checkout/setup-node SHAs whose upstream action manifests were verified at the exact refs. This does not certify their full implementation or nested deps.

**Limitations:**
- Direct references only; external actions and nested external workflow chains still require separate transitive review or dependency lock evidence.
- Does not inspect shell scripts/downloaded binary or package/container dependencies, permissions, triggers, logs/secrets, Dockerfile/Helm or report vulnerability scan results. Those require purpose-built checks.
- No CI enforcement or repository Actions allowlist settings are changed by the script. It does not execute workflow code. Prepare reviewed hash-pinned Python tooling before adding a required CI check.
- No consumer has migrated. Keep private consumer lists and internal refs out of public docs.
- Store approvals, versions, provenance, scope, and exceptions alongside the machine-readable policy. The candidate allowlist is not a blanket grant to GitHub Marketplace or Docker organizations.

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
