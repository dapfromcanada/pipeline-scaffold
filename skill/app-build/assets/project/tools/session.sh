#!/bin/sh
# Start a warm Claude Code session for one module, limited to that module's files.
#   tools/session.sh jobs      -> a "jobs" session
#   tools/session.sh           -> the overseer (no limit; see oversight/LEAD.md)
# Run from the repo root. In the Code tab, a .agent-module marker file does the same job (see
# .claude/hooks/module_guard.py); if both are set they must name the same module.
if [ -n "$1" ]; then
  if [ ! -f "modules/$1/MODULE.md" ]; then
    echo "No module called '$1' (modules/$1/MODULE.md is missing)." >&2
    exit 3
  fi
  AGENT_MODULE="$1" exec claude
else
  exec claude
fi
