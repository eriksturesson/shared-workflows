"""Report direct GitHub workflow/action uses and enforce an exact-reference policy.

This is deliberately a direct-reference scanner, not a transitive supply-chain
attestation. Run from a checked-out repository with PyYAML 6.0.3 installed.
"""
import argparse
import json
import re
import sys
from pathlib import Path

import yaml

SHA = re.compile(r"^[-.\w]+/[-.\w]+(?:/[-.\w]+)*@[a-fA-F0-9]{40}$")
DIGEST = re.compile(r"^docker://[^@\s]+@sha256:[a-f0-9]{64}$")


class UniqueLoader(yaml.BaseLoader):
    pass


def unique_mapping(loader, node):
    result = {}
    for key_node, value_node in node.value:
        key = loader.construct_object(key_node)
        if not isinstance(key, str) or key in result:
            raise ValueError(f"duplicate or non-scalar YAML key: {key!r}")
        result[key] = loader.construct_object(value_node)
    return result


UniqueLoader.add_constructor("tag:yaml.org,2002:map", unique_mapping)


def read_yaml(path):
    value = yaml.load(path.read_text(encoding="utf-8"), Loader=UniqueLoader)
    if not isinstance(value, dict):
        raise ValueError("expected YAML mapping")
    return value


def audit(root, policy):
    root = Path(root).resolve()
    allowed = set(policy["allowed_references"])
    allowed_runners = set(policy["public_runner_labels"])
    refs, violations = [], []

    for entry in sorted(allowed):
        if not isinstance(entry, str) or not (SHA.fullmatch(entry) or DIGEST.fullmatch(entry)):
            violations.append(dict(file="policy", context="allowed_references", reason=f"allowlist entry must use a full commit SHA or container digest: {entry!r}"))
    visited = set()

    def fail(path, context, reason):
        violations.append(dict(file=str(path.relative_to(root)), context=context, reason=reason))

    def local_target(ref, workflow):
        inner = root / ref[2:]
        if workflow:
            if inner.parent.resolve() != (root / ".github/workflows").resolve():
                raise ValueError("local reusable workflow must be under .github/workflows")
            choices = [inner]
        else:
            choices = [inner / "action.yml", inner / "action.yaml"]
        found = [p for p in choices if p.is_file()]
        if len(found) != 1:
            raise ValueError("local target missing or ambiguous")
        target = found[0].resolve()
        target.relative_to(root)
        return target

    def reference(path, context, value, workflow=False):
        row = dict(file=str(path.relative_to(root)), context=context, reference=value)
        refs.append(row)
        if not isinstance(value, str):
            row["status"] = "denied"
            fail(path, context, "uses must be a static scalar")
            return
        if value.startswith("./"):
            try:
                target = local_target(value, workflow)
                row["status"] = "local"
                visit(target, workflow)
            except (ValueError, OSError) as exc:
                row["status"] = "denied"
                fail(path, context, str(exc))
            return
        if not (SHA.fullmatch(value) or (not workflow and DIGEST.fullmatch(value))):
            row["status"] = "denied"
            fail(path, context, "external reference must use a full commit SHA or container digest")
        elif value not in allowed:
            row["status"] = "denied"
            fail(path, context, "reference not in exact allowlist")
        else:
            row["status"] = "direct-allowed"
            row["transitive_review"] = "required"

    def steps(path, context, items):
        if not isinstance(items, list):
            fail(path, context, "steps must be a sequence")
            return
        for index, step in enumerate(items):
            loc = f"{context}.steps[{index}]"
            if not isinstance(step, dict):
                fail(path, loc, "step must be a mapping")
            elif "uses" in step:
                reference(path, loc, step["uses"])

    def visit(path, workflow):
        if path in visited:
            return
        visited.add(path)
        try:
            data = read_yaml(path)
            if workflow:
                if policy.get("require_explicit_permissions"):
                    perms = data.get("permissions")
                    if not isinstance(perms, dict):
                        fail(path, "permissions", "workflow must declare an explicit least-privilege top-level permissions mapping")
                    elif any(v == "write-all" for v in perms.values()):
                        fail(path, "permissions", "write-all permission is forbidden")
                if policy.get("forbid_pull_request_target"):
                    triggers = data.get("on")
                    has_prt = (
                        triggers == "pull_request_target"
                        or (isinstance(triggers, list) and "pull_request_target" in triggers)
                        or (isinstance(triggers, dict) and "pull_request_target" in triggers)
                    )
                    if has_prt:
                        fail(path, "on", "pull_request_target trigger is forbidden in public shared workflows")
                jobs = data.get("jobs")
                if not isinstance(jobs, dict):
                    raise ValueError("workflow has no jobs mapping")
                for jobid, job in jobs.items():
                    ctx = f"jobs.{jobid}"
                    if not isinstance(job, dict):
                        fail(path, ctx, "job must be a mapping")
                        continue
                    if "uses" in job:
                        reference(path, ctx, job["uses"], workflow=True)
                    else:
                        runner = job.get("runs-on")
                        if policy.get("public_only", True) and (
                            not isinstance(runner, str) or runner not in allowed_runners
                        ):
                            fail(path, ctx, "public job runner must be an approved static hosted label")
                        steps(path, ctx, job.get("steps", []))
            else:
                runs = data.get("runs")
                if not isinstance(runs, dict):
                    raise ValueError("action has no runs mapping")
                if runs.get("using") == "composite":
                    steps(path, "runs", runs.get("steps", []))
                else:
                    # No arbitrary local JS or Docker actions are silently approved.
                    fail(path, "runs.using", "non-composite local action requires separate review and scanner support")
        except (ValueError, OSError, yaml.YAMLError) as exc:
            fail(path, "parse", str(exc))

    for path in sorted((root / ".github/workflows").glob("*.y*ml")):
        try:
            resolved = path.resolve()
            resolved.relative_to(root)
            visit(resolved, True)
        except ValueError:
            fail(path, "path", "workflow path escapes repository")
    for filename in ("action.yml", "action.yaml"):
        for path in sorted(root.glob(f"actions/**/{filename}")):
            try:
                resolved = path.resolve()
                resolved.relative_to(root)
                visit(resolved, False)
            except ValueError:
                fail(path, "path", "action path escapes repository")
    return {"scope": "direct references only", "references": refs, "violations": violations, "files_scanned": len(visited)}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--root", type=Path, default=Path("."))
    parser.add_argument("--policy", type=Path, required=True)
    args = parser.parse_args()
    policy = json.loads(args.policy.read_text(encoding="utf-8"))
    report = audit(args.root, policy)
    print(json.dumps(report, indent=2))
    return 1 if report["violations"] else 0


if __name__ == "__main__":
    sys.exit(main())
