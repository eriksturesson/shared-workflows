# Workflow catalog

Status: v1.1.0 candidate (backward-compatible extension of immutable v1.0.0 `a333a50aaa0f1eda106f35206de9a4d52fba4d30`).

| Path | Purpose | Runner | Inputs |
|---|---|---|---|
| .github/workflows/node-ci.yml | Node/npm repo CI (no deploy) | Fixed GitHub-hosted Ubuntu | node-version (24), npm-version (''), install-dependencies (true), run-lint (true), run-tests (true), run-build (true) |
| actions/node-ci/action.yml | Reusable npm steps; caller must check out repository first | Caller job runner | same inputs; string booleans; `npm-version` strictly validated as numeric major/minor/patch |
| .github/workflows/smoke.yml | Self-test of reusable workflow and optional inputs on PR | GitHub-hosted | none |

Caller prerequisites: npm lockfile, project in repository root, scripts lint/test/build unless explicitly disabled after confirming equivalent existing checks. No secrets passed. Read-only token and checkout credentials not persisted. No arbitrary run input. The public reusable workflow never provisions a personal runner; trusted private wrappers may call the composite action within their own authorized runner job. Do not select private runners from public caller repos.

References (exact pinned commits):
- actions/checkout@3d3c42e5aac5ba805825da76410c181273ba90b1
- actions/setup-node@8fccf151e3ba8038c300f83b40c8fd1e94f9c5ce
- eriksturesson/shared-workflows/actions/node-ci@cdbb678b434cf09593dcda3d9f996e4585b6f120 (own reviewed v1.1 composite implementation commit)
- local callable ./.github/workflows/node-ci.yml from smoke test

Version contract: use reviewed full workflow commit SHA with a human version comment; publish immutable minor release `v1.1.0` only after all checks pass; later major v2, v3 for breaking contract changes. No moving ref used for production.

---
### AI attribution
**Last AI action:** Updated
**Agent:** Home Infra bot (AI)
**Via:** GitHub
**Timestamp:** 2026-12-21 (Europe/Stockholm)
