"""Tokens for each clean run: `python usage.py RUNS`. New input, writing to the cache, and output; reading from the cache is left out."""

import json
import pathlib
import sys

print("program\ttokens\tturns\tseconds\ttool_calls")
for path in sorted(pathlib.Path(sys.argv[1]).glob("*.jsonl")):
    lines = [json.loads(line) for line in path.open()]
    end, use = lines[-1], lines[-1]["usage"]
    calls = sum(part.get("type") == "tool_use" for line in lines if line["type"] == "assistant" for part in line["message"]["content"])
    print(path.stem, use["input_tokens"] + use["cache_creation_input_tokens"] + use["output_tokens"], end["num_turns"], end["duration_ms"] // 1000, calls, sep="\t")
