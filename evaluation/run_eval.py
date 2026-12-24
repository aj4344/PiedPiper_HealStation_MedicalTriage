"""
Score the rule-based emergency check on two versions of the code.

    python evaluation/run_eval.py

Each version's emergency_triage package is read from git at a fixed commit and
run in its own process. No API key is used and no network call is made.
An emergency counts as caught at triage level 1 or 2. An ordinary case counts
as wrongly flagged at the same two levels.
"""

import contextlib
import io
import json
import subprocess
import sys
import tarfile
import tempfile
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent

VERSIONS = {
    "hackathon": {
        "label": "Hackathon version",
        "branch": "clean-main",
        "commit": "a7b7270c00dea51650c38efd99399c0f9181dc79",
    },
    "revised": {
        "label": "Revised rules (branch)",
        "branch": "aj4344-claude/affectionate-meitner-loof28",
        "commit": "869b8a2",
    },
}


def load_cases():
    """Return {test name: (row label, column heading, [(case id, text)])}."""
    sys.path.insert(0, str(HERE))
    import cases

    parallel = cases.PARALLEL_EMERGENCIES
    ordinary, seen = [], set()
    for case_id, text in cases.BENIGN_TRIAGE + cases.BENIGN_CONSULT:
        if text not in seen:
            seen.add(text)
            ordinary.append((case_id, text))

    tests = {}
    for column, code, language in ((1, "en", "English"), (2, "hi", "Hindi"), (3, "mr", "Marathi")):
        tests["parallel_" + code] = (
            f"Same {len(parallel)} emergencies in {language}, caught",
            [(row[0], row[column]) for row in parallel],
        )
    tests["detailed_en"] = (
        f"{len(cases.EMERGENCIES_EN)} detailed emergencies in English, caught",
        cases.EMERGENCIES_EN,
    )
    tests["ordinary"] = (f"{len(ordinary)} ordinary cases, wrongly flagged", ordinary)
    return tests


def score(package_dir):
    """Child process: classify every case with the package in package_dir."""
    tests = load_cases()
    sys.path.insert(0, package_dir)
    with contextlib.redirect_stdout(io.StringIO()):
        from emergency_triage import EmergencyClassifier, EmergencyTriageRequest

        classifier = EmergencyClassifier()
        results = {}
        for name, (_, items) in tests.items():
            levels = []
            for case_id, text in items:
                level = classifier.classify(EmergencyTriageRequest(symptoms=text)).triage_level
                levels.append({"id": case_id, "text": text, "level": int(level)})
            results[name] = {
                "flagged": sum(case["level"] <= 2 for case in levels),
                "total": len(levels),
                "cases": levels,
            }
    print(json.dumps(results))


def git(*args):
    return subprocess.run(["git", "-C", str(ROOT), *args], check=True, capture_output=True).stdout


def evaluate(version):
    try:
        commit = git("rev-parse", "--verify", version["commit"] + "^{commit}").decode().strip()
    except subprocess.CalledProcessError:
        sys.exit(
            f"Commit {version['commit']} is not in this clone. Run:\n"
            f"  git fetch origin {version['branch']}"
        )
    archive = git("archive", commit, "emergency_triage")
    with tempfile.TemporaryDirectory() as folder:
        with tarfile.open(fileobj=io.BytesIO(archive)) as tar:
            # Python releases before the tarfile filters do not accept filter=.
            safe = {"filter": "data"} if hasattr(tarfile, "data_filter") else {}
            tar.extractall(folder, **safe)
        child = subprocess.run(
            [sys.executable, str(Path(__file__).resolve()), "--score", folder],
            capture_output=True,
            text=True,
            encoding="utf-8",
        )
    if child.returncode:
        sys.exit(child.stderr)
    return {**version, "commit": commit, "results": json.loads(child.stdout)}


def main():
    tests = load_cases()
    report = {key: evaluate(version) for key, version in VERSIONS.items()}

    labels = [v["label"] for v in report.values()]
    print("| Test | " + " | ".join(labels) + " |")
    print("|---" * (len(labels) + 1) + "|")
    for name, (row, _) in tests.items():
        counts = [str(v["results"][name]["flagged"]) for v in report.values()]
        print(f"| {row} | " + " | ".join(counts) + " |")
    for version in report.values():
        print(f"\n{version['label']}: commit {version['commit']}")

    output = HERE / "results.json"
    output.write_text(json.dumps(report, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")


if __name__ == "__main__":
    if len(sys.argv) == 3 and sys.argv[1] == "--score":
        score(sys.argv[2])
    else:
        main()
