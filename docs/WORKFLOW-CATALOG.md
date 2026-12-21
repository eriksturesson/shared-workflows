# Workflow catalog

Status: stage 1 — composite action; reusable workflow will follow, pinned to a landed main commit.

| Path | Purpose | Runner | Inputs |
|---|---|---|---|
| actions/node-ci/action.yml | Reusable npm steps; caller must check out repository first | Caller job runner | same inputs; string booleans |
| .github/workflows/smoke.yml | Self-test of composite action on PR and main | GitHub-hosted | none |

Caller prerequisites: npm lockfile, project in repository root, scripts lint/test/build unless explicitly disabled after confirming equivalent existing checks. No secrets passed. Read-only token and checkout credentials not persisted. No arbitrary run input. The public reusable workflow never provisions a personal runner; trusted private wrappers may call the composite action within their own authorized runner job. Do not select private runners from public caller repos.

References (candidate; external manifest retrieved from official owner at pinned commit):
- actions/checkout@3d3c42e5aac5ba805825da76410c181273ba90b1
- actions/setup-node@8fccf151e3ba8038c300f83b40c8fd1e94f9c5ce
- local composite `./actions/node-ci` from same-repository smoke test

Version contract: use reviewed full workflow commit SHA with a human version comment; release v1.0.0 only after tests and branch/access rules; later major v2, v3 for breaking contract changes. No moving ref used for production.

Testing: YAML parsed and structural assertions passed; fixture npm ci/lint/test/build passed locally using Node 24 and no external dependencies. Original reusable smoke passed. The staged composite smoke must pass before landing; the wrapper must thereafter pin the landed action commit rather than a disposable feature-branch commit.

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
