"""List what one agent did, from its transcript: `python audit.py TRANSCRIPT FOLDER`."""
import json
import re
import sys

transcript, folder = sys.argv[1:]
calls = models = 0
paths, models = set(), set()
for line in open(transcript):
    message = json.loads(line).get("message") or {}
    if message.get("model"):
        models.add(message["model"])
    for part in message.get("content") or []:
        if isinstance(part, dict) and part.get("type") == "tool_use":
            calls += 1
            paths |= set(re.findall(r"(?:/home|/tmp|~|\.\.)[\w./~-]*", json.dumps(part["input"])))
outside = sorted(p for p in paths if not p.startswith(folder))
print(json.dumps({"folder": folder.split("/")[-1], "models": sorted(models), "tool_calls": calls, "outside": outside}))
