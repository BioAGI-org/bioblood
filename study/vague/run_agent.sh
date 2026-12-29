#!/bin/sh
# Run one agent in a clean session: sh run_agent.sh RUNS NAME
# Safe mode leaves out the user's instructions, notes, hooks and plugins. The sandbox shows the agent its own folder
# as ~/Build/job, the Python tools and the program that runs it, and gives it a /tmp of its own. The rest of ~/Build,
# with the tests, is not there. The transcript goes to RUNS/NAME.jsonl.
set -eu
runs=$(realpath "$1") name=$2 tools=$(realpath "$1/../tools")
for v in $(env | sed -n 's/^\(CLAUDE[A-Z_]*\)=.*/\1/p'); do unset "$v"; done
exec timeout 1200 bwrap --ro-bind / / --dev /dev --proc /proc --tmpfs /tmp \
    --bind "$HOME/.claude" "$HOME/.claude" --bind "$HOME/.claude.json" "$HOME/.claude.json" \
    --tmpfs "$HOME/.claude/projects" --tmpfs "$HOME/Build" --bind "$runs/$name" "$HOME/Build/job" --ro-bind "$tools" "$tools" \
    --chdir "$HOME/Build/job" --die-with-parent --unshare-pid \
    claude -p --safe-mode --strict-mcp-config --model claude-haiku-5-5 --permission-mode auto \
    --tools Bash,Read,Edit,Write --output-format stream-json --verbose --no-session-persistence \
    < "$runs/$name.prompt.txt" > "$runs/$name.jsonl" 2> "$runs/$name.err"
