"""Filter production only, never the CI gate. Adapted from pipeline-templates."""
import json
import os
import re
import subprocess

SAFE = {
    "README.md", "docs/verification.md",
    ".github/scripts/report-pr-main.cjs",
    ".github/scripts/report-pr-main.test.mjs",
    ".github/workflows/pr-main-timing.yml",
}


def decide(paths, previous_ok):
    return "skip" if paths and set(paths) <= SAFE and previous_ok() else "publish"


def previous_ok(base):
    repo = os.environ["GITHUB_REPOSITORY"]
    query = (f"repos/{repo}/actions/workflows/ci-pages.yml/runs"
             f"?event=push&branch=main&head_sha={base}&per_page=2")
    try:
        data = json.loads(subprocess.check_output(["gh", "api", query], timeout=20))
        run, = data["workflow_runs"]
        if not (data["total_count"] == 1 and run["head_sha"] == base
                and run["event"] == "push" and run["head_branch"] == "main"
                and run["conclusion"] == "success"):
            return False
        url = (f"repos/{repo}/actions/runs/{int(run['id'])}/attempts/"
               f"{int(run['run_attempt'])}/jobs?per_page=100")
        jobs = json.loads(subprocess.check_output(["gh", "api", url], timeout=20))["jobs"]
        target = "deploy-pages"
        if any(j["name"] == target and j["conclusion"] == "success" for j in jobs):
            return True
        skipped = any(j["name"] in {target, target.split(" / ")[0]}
                      and j["conclusion"] == "skipped" for j in jobs)
        return skipped and any(
            j["name"] == "verify" and j["conclusion"] == "success"
            and any(step["name"] == "No release inputs changed" and step["conclusion"] == "success"
                    for step in j["steps"]) for j in jobs)
    except (OSError, ValueError, KeyError, TypeError, subprocess.SubprocessError):
        return False


def main():
    base, head = os.environ["BEFORE"], os.environ["GITHUB_SHA"]
    result = "publish"
    if all(re.fullmatch("[0-9a-f]{40}", sha) and sha != "0"*40 for sha in (base, head)):
        diff = subprocess.run(["git", "diff", "--no-renames", "--name-only", "-z",
                               base, head, "--"], capture_output=True)
        if diff.returncode == 0:
            paths = [os.fsdecode(p) for p in diff.stdout.split(b"\0") if p]
            result = decide(paths, lambda: previous_ok(base))
    with open(os.environ["GITHUB_OUTPUT"], "a") as out:
        print("decision=" + result, file=out)
    print("Release decision:", result)


if __name__ == "__main__":
    main()
