"""
Score the rule-based emergency check on two versions of the rules.

    pip install -r evaluation/requirements.txt
    python evaluation/run_eval.py

Both versions are read from this repository: the December 2025 hackathon rules
in evaluation/baseline_dec2025, and the current emergency_triage package. Each
runs in its own process. No API key is used and no network call is made.
An emergency counts as caught at triage level 1 or 2. An ordinary case counts
as wrongly flagged at the same two levels.
"""

import contextlib
import importlib
import io
import json
import os
import subprocess
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent

VERSIONS = {
    "baseline": {
        "label": "Hackathon version (Dec 2025)",
        "package": "evaluation/baseline_dec2025",
    },
    "revised": {
        "label": "Revised rules (current)",
        "package": "emergency_triage",
    },
}


def load_cases():
    """Return {test name: (row label, [(case id, text)])}."""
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


def score(key):
    """Child process: classify every case with one version of the rules."""
    tests = load_cases()
    package_dir = ROOT / VERSIONS[key]["package"]
    sys.path.insert(0, str(package_dir.parent))
    with contextlib.redirect_stdout(io.StringIO()):
        package = importlib.import_module(package_dir.name)
        classifier = package.EmergencyClassifier()
        results = {}
        for name, (_, items) in tests.items():
            levels = []
            for case_id, text in items:
                request = package.EmergencyTriageRequest(symptoms=text)
                level = classifier.classify(request).triage_level
                levels.append({"id": case_id, "text": text, "level": int(level)})
            results[name] = {
                "flagged": sum(case["level"] <= 2 for case in levels),
                "total": len(levels),
                "cases": levels,
            }
    print(json.dumps(results))


def evaluate(key):
    child = subprocess.run(
        [sys.executable, str(Path(__file__).resolve()), "--score", key],
        capture_output=True,
        text=True,
        encoding="utf-8",
        env={**os.environ, "PYTHONIOENCODING": "utf-8"},
    )
    if child.returncode:
        sys.exit(child.stderr)
    return {**VERSIONS[key], "results": json.loads(child.stdout)}


def main():
    tests = load_cases()
    report = {key: evaluate(key) for key in VERSIONS}

    labels = [version["label"] for version in report.values()]
    print("| Test | " + " | ".join(labels) + " |")
    print("|---" * (len(labels) + 1) + "|")
    for name, (row, _) in tests.items():
        counts = [str(version["results"][name]["flagged"]) for version in report.values()]
        print(f"| {row} | " + " | ".join(counts) + " |")

    output = HERE / "results.json"
    output.write_text(json.dumps(report, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")


if __name__ == "__main__":
    if len(sys.argv) == 3 and sys.argv[1] == "--score":
        score(sys.argv[2])
    else:
        main()
