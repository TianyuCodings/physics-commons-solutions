#!/usr/bin/env python3
"""Judge of a batch task: runs each problem's own Physics Commons checker (tests/verifier/<pid>/check.py, unchanged)
on /workspace/submission/<pid>/ and writes the Harbor reward: the sum of the scores of the valid results.
check_output.txt has one line per problem, "<pid>: <verdict JSON>"; the judged submission is kept."""
import json, os, shutil, subprocess, sys, tempfile
from concurrent.futures import ThreadPoolExecutor

TIMEOUT = 600
PARALLEL = 3
HERE = os.path.dirname(os.path.abspath(__file__))
SUB = os.environ.get("PC_SUBMISSION", "/workspace/submission")
OUT = os.environ.get("PC_VERIFIER_LOGS", "/logs/verifier")
PIDS = json.load(open(os.path.join(HERE, "batch.json")))["pids"]


def check(pid):
    sub = os.path.join(SUB, pid)
    if not os.path.isfile(os.path.join(sub, "Solution.lean")):
        return pid, {"valid": False, "score": None, "message": "no submission/%s/Solution.lean" % pid}, ""
    work = tempfile.mkdtemp(prefix="pc-check-%s-" % pid)
    pkg = os.path.join(work, "pkg")
    shutil.copytree(os.path.join(HERE, "verifier", pid), pkg)
    env = {"PATH": "/opt/lean-env/elan/toolchains/leanprover--lean4---v4.35.0/bin:/opt/lean-env/bin:/usr/bin:/bin",
           "HOME": work, "TMPDIR": work, "LANG": "C.UTF-8", "LC_ALL": "C.UTF-8"}
    try:
        p = subprocess.run([sys.executable, "-I", "check.py", sub], cwd=pkg, env=env, timeout=TIMEOUT,
                           stdout=subprocess.PIPE, stderr=subprocess.STDOUT)
        out = p.stdout.decode(errors="replace")
    except subprocess.TimeoutExpired:
        return pid, {"valid": False, "score": None, "message": "checker timed out"}, ""
    for line in out.splitlines()[::-1]:
        line = line.strip()
        if line.startswith("{"):
            try:
                return pid, json.loads(line), out
            except ValueError:
                pass
    return pid, {"valid": False, "score": None, "message": "no verdict (exit %s)" % p.returncode}, out


def main():
    os.makedirs(OUT, exist_ok=True)
    try:
        shutil.copytree(SUB, os.path.join(OUT, "submission"), dirs_exist_ok=True,
                        ignore=shutil.ignore_patterns("__pycache__", "*.pyc", ".lake"))
    except Exception as e:
        print("note: could not keep a copy of the submission: %s" % e)
    with ThreadPoolExecutor(PARALLEL) as ex:
        results = list(ex.map(check, PIDS))
    total, lines, full = 0.0, [], []
    for pid, v, out in results:
        if v.get("valid") is True and isinstance(v.get("score"), (int, float)):
            total += float(v["score"])
        lines.append("%s: %s" % (pid, json.dumps(v)))
        full.append("===== %s =====\n%s" % (pid, out))
    open(os.path.join(OUT, "check_output_full.txt"), "w").write("\n".join(full))
    open(os.path.join(OUT, "check_output.txt"), "w").write("\n".join(lines) + "\n")
    print("\n".join(lines))
    res = {"reward": total, "valid": 1, "score": total}
    with open(os.path.join(OUT, "reward.json"), "x") as f:
        json.dump(res, f)
    print(json.dumps(res))
    return 0


if __name__ == "__main__":
    sys.exit(main())
