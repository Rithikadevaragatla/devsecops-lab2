"""Run the same classroom checks locally and in CI."""

import argparse
import os
from pathlib import Path
import subprocess
import sys
from tempfile import TemporaryDirectory
from zipfile import ZIP_DEFLATED, ZipFile


ROOT = Path(__file__).resolve().parents[1]
REPORTS = ROOT / "reports"


def run(*command):
    try:
        return subprocess.run(command, cwd=ROOT, check=False).returncode
    except FileNotFoundError:
        print(f"Missing executable: {command[0]}", file=sys.stderr)
        return 127


def tests():
    return run(sys.executable, "-m", "unittest", "-v")


def semgrep():
    REPORTS.mkdir(exist_ok=True)
    report = REPORTS / "semgrep.json"
    report.unlink(missing_ok=True)
    executable_name = "semgrep.exe" if os.name == "nt" else "semgrep"
    executable = Path(sys.executable).with_name(executable_name)
    return run(
        str(executable), "scan",
        "--config", "security/semgrep.yml", "--error", "--strict",
        "--metrics", "off", "--disable-version-check", "--no-rewrite-rule-ids",
        "--json-output", str(report), "app.py",
    )


def trivy():
    REPORTS.mkdir(exist_ok=True)
    report = REPORTS / "trivy.json"
    report.unlink(missing_ok=True)
    with TemporaryDirectory(prefix="trivy-cache-", dir=REPORTS) as cache:
        return run(
            "trivy", "--cache-dir", cache, "config",
            "--skip-check-update", "--skip-version-check",
            "--misconfig-scanners", "dockerfile",
            "--severity", "HIGH,CRITICAL", "--exit-code", "5",
            "--format", "json", "--output", str(report), "Dockerfile",
        )


def check_all():
    results = {"Unit tests": tests(), "Semgrep": semgrep(), "Trivy": trivy()}
    print()
    for name, code in results.items():
        print(f"{name}: exit {code}")
    print(f"Reports: {REPORTS}")
    return int(any(results.values()))


def package():
    destination = ROOT / "dist" / "release-candidate.zip"
    destination.parent.mkdir(exist_ok=True)
    with ZipFile(destination, "w", compression=ZIP_DEFLATED) as archive:
        for name in ("app.py", "Dockerfile", ".dockerignore"):
            archive.write(ROOT / name, name)
    print(destination)
    return 0


def main():
    tasks = {
        "tests": tests, "semgrep": semgrep, "trivy": trivy,
        "all": check_all, "package": package,
    }
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("task", choices=tasks)
    args = parser.parse_args()
    return tasks[args.task]()


if __name__ == "__main__":
    raise SystemExit(main())
