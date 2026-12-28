"""Runs crosshair on proofs.py and fails unless every rule is confirmed over all paths."""

import subprocess
import sys

result = subprocess.run(
    [sys.executable, "-m", "crosshair", "check", "--analysis_kind=icontract", "--report_all",
     "--per_condition_timeout=10", "proofs.py"],
    capture_output=True, text=True, timeout=50,
)
lines = [line for line in (result.stdout + result.stderr).splitlines() if "proofs.py" in line]
print("\n".join(lines))
confirmed = sum("Confirmed over all paths" in line for line in lines)
bad = [line for line in lines if "Confirmed over all paths" not in line]
if result.returncode != 0 or bad or confirmed != 2:
    sys.exit(f"proofs failed: exit {result.returncode}, confirmed {confirmed}/2")
print(f"all {confirmed} proofs confirmed")
