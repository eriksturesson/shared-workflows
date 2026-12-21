# Security and contribution policy

This repository is intended for generic, reusable CI workflows. No private infrastructure details, credential names specific to internal systems, credentials, private consumer inventory, or logs may be published here.

- Only the repository owner and explicitly approved maintainers may change upstream code or releases. Others may propose pull requests from forks, not directly modify upstream.
- Protect the default branch and release refs using GitHub settings as supported; review workflow files, composite actions, dependencies and CODEOWNERS itself. CODEOWNERS alone does not enforce approval. Do not configure an impossible self-review requirement for a sole maintainer.
- Use reviewed full commit SHAs for actions and reusable workflows; update intentionally through reviewed PRs. Verify transitive dependencies as well as direct references. Prefer immutable releases when available.
- Public consumers must use GitHub-hosted runners. Never make a general workflow an unrestricted runner selector.
- Use least privilege, minimal token permissions, explicit secrets, trusted inputs, and avoid privileged execution of untrusted pull request code.
- No production deployments or sensitive credentials in shared public workflows by default.
- Prefer official upstream actions; wrap stable interfaces; document provenance, supported use and tests.

**Bootstrap status:** Repository initialized; ruleset enforcement and effective collaborator access must be verified before publishing runnable shared workflows or adopting them in consumers.

References: [Secure use](https://docs.github.com/en/actions/reference/security/secure-use), [CODEOWNERS](https://docs.github.com/en/repositories/managing-your-repositorys-settings-and-features/customizing-your-repository/about-code-owners).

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
