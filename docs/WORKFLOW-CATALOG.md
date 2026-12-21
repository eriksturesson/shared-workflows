# Workflow catalog

Status: v1.0.0 candidate for release; pinned composite is already landed on main.

| Path | Purpose | Runner | Inputs |
|---|---|---|---|
| .github/workflows/node-ci.yml | Node/npm repo CI (no deploy) | Fixed GitHub-hosted Ubuntu | node-version (24), run-lint, run-tests, run-build (true) |
| actions/node-ci/action.yml | Reusable npm steps; caller must check out repository first | Caller job runner | same inputs; string booleans |
| .github/workflows/smoke.yml | Self-test of reusable workflow on PR | GitHub-hosted | none |

Caller prerequisites: npm lockfile, project in repository root, scripts lint/test/build unless explicitly disabled after confirming equivalent existing checks. No secrets passed. Read-only token and checkout credentials not persisted. No arbitrary run input. The public reusable workflow never provisions a personal runner; trusted private wrappers may call the composite action within their own authorized runner job. Do not select private runners from public caller repos.

References (candidate; external manifest retrieved from official owner at pinned commit):
- actions/checkout@3d3c42e5aac5ba805825da76410c181273ba90b1
- actions/setup-node@8fccf151e3ba8038c300f83b40c8fd1e94f9c5ce
- eriksturesson/shared-workflows/actions/node-ci@b5e044378d59a3aab5b799a29740f239945797a5 (own reviewed implementation commit)
- local callable ./.github/workflows/node-ci.yml from smoke test

Version contract: use reviewed full workflow commit SHA with a human version comment; release v1.0.0 only after tests and branch/access rules; later major v2, v3 for breaking contract changes. No moving ref used for production.

Testing: YAML parsed and structural assertions passed; fixture npm ci/lint/test/build passed locally using Node 24 and no external dependencies. Stage 1 direct composite GitHub smoke passed (run 50819184011). Stage 2 verifies both composite and callable workflow against the landed SHA.

---
### AI attribution
**Last AI action:** Updated
**Agent:** ChatGPT
**Model:** not exposed
**Runtime:** ChatGPT
**Via:** GitHub
**Workflow:** n/a
**Run:** not exposed
**Timestamp:** 2026-12-21 (Europe/Stockholm)
