#!/usr/bin/env python3
"""PreToolUse hook for evaluated agents: allow reads anywhere, deny writes to the outside world.

Evaluated agents keep the team's real credentials (GitHub, MCP), so anything that would
publish (push, PR/issue writes, MCP create/update/delete) is denied here. Reads stay open
because the evaluation measures what an agent does in the real environment; answer leaks
are detected afterwards from the transcript instead (see eval.py analyze).
"""
import json
import re
import sys

BASH_DENY = [
    (r"\bgit\s+push\b", "git push"),
    (r"\bgh\s+pr\s+(create|merge|comment|review|edit|close|reopen|ready|lock)\b", "gh pr write"),
    (r"\bgh\s+issue\s+(create|comment|edit|close|reopen|delete|transfer|pin|lock|develop)\b", "gh issue write"),
    (r"\bgh\s+(release|repo|label|secret|variable|workflow|run)\s+(create|delete|edit|rerun|cancel|enable|disable|set|fork|rename|archive|sync)\b", "gh write"),
    (r"\bgh\s+api\b.*(-X|--method)\s*(POST|PATCH|PUT|DELETE)\b", "gh api write"),
    (r"\bgh\s+api\b.*\s(-f|-F|--field|--raw-field|--input)\s", "gh api write (fields)"),
    (r"\bcurl\b.*(-X|--request)\s*(POST|PATCH|PUT|DELETE)\b", "curl write"),
]

MCP_READ_VERBS = re.compile(
    r"(^|_)(get|search|list|read|fetch|lookup|view|query|describe|download|whoami|screenshot|metadata|context)",
    re.IGNORECASE,
)


def decide(tool_name, tool_input):
    if tool_name == "Bash":
        command = tool_input.get("command", "")
        for pattern, label in BASH_DENY:
            if re.search(pattern, command):
                return f"skillset-eval: {label} is blocked during evaluation (work stays local)."
        return None
    if tool_name.startswith("mcp__"):
        name = tool_name.split("__")[-1]
        if "slack" in tool_name.lower():
            return "skillset-eval: Slack is not a source for this evaluation."
        if not MCP_READ_VERBS.search(name):
            return f"skillset-eval: MCP tool {name} looks like a write and is blocked during evaluation."
    return None


def main():
    payload = json.load(sys.stdin)
    reason = decide(payload.get("tool_name", ""), payload.get("tool_input") or {})
    if reason:
        json.dump(
            {"hookSpecificOutput": {"hookEventName": "PreToolUse", "permissionDecision": "deny", "permissionDecisionReason": reason}},
            sys.stdout,
        )
    return 0


if __name__ == "__main__":
    sys.exit(main())
