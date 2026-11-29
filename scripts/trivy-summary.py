
#!/usr/bin/env python3

import json
import sys
from pathlib import Path


def get_vulnerability_counts(report_path):
    path = Path(report_path)

    if not path.exists():
        raise FileNotFoundError(f"Report not found: {report_path}")

    with path.open("r", encoding="utf-8") as file:
        report = json.load(file)

    counts = {"CRITICAL": 0, "HIGH": 0}

    for result in report.get("Results") or []:
        for vulnerability in result.get("Vulnerabilities") or []:
            severity = vulnerability.get("Severity", "UNKNOWN").upper()

            if severity in counts:
                counts[severity] += 1

    return counts


def main():
    reports = {
        "API Image": sys.argv[1] if len(sys.argv) > 1 else "reports/api-scan.json",
        "Frontend Image": sys.argv[2] if len(sys.argv) > 2 else "reports/frontend-scan.json"
    }

    if len(sys.argv) not in (1, 3):
        raise ValueError("Provide either zero or exactly two report paths.")

    total_critical = 0
    total_high = 0

    print("\n========== TRIVY SECURITY SUMMARY ==========\n")

    for image_name, report_path in reports.items():
        counts = get_vulnerability_counts(report_path)

        print(image_name)
        print(f"  CRITICAL: {counts['CRITICAL']}")
        print(f"  HIGH:     {counts['HIGH']}")
        print()

        total_critical += counts["CRITICAL"]
        total_high += counts["HIGH"]

    print("--------------------------------------------")
    print(f"TOTAL CRITICAL: {total_critical}")
    print(f"TOTAL HIGH:     {total_high}")
    print("============================================")


if __name__ == "__main__":
    try:
        main()
    except (OSError, json.JSONDecodeError, TypeError, ValueError) as error:
        print(f"ERROR: {error}", file=sys.stderr)
        sys.exit(1)
