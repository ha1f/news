#!/usr/bin/env python3
"""skillset-eval harness: the mechanical stages of the evaluation.

Every stage reads eval.yaml and the output directory, writes its results as files, and skips
work whose result file already exists, so any stage can be re-run to resume.

  collect     list merged PRs with linked issues, write candidates for triage
  tasks       validate the task files written by triage
  homes       build one HOME per variant and install its skillset there
  doctor      check that each variant HOME can run `claude -p` and sees its skills
  run         blind re-implementation: task x variant x n headless runs
  reference   evidence (screenshots) for the real PR, under the same instructions
  measure     lint (auto-fix), build, test, diff size for every run and the real PR
  judge       anonymous findings-based judging, one call per candidate
  report      report.md and compare/<pr>.html
  status      what is done and what is left
"""
import argparse
import concurrent.futures
import datetime as dt
import hashlib
import html
import json
import os
import queue
import random
import re
import shutil
import signal
import subprocess
import sys
import time
from pathlib import Path

import yaml

SKILL_DIR = Path(__file__).resolve().parent.parent
PROMPTS = SKILL_DIR / "prompts"
GUARD = Path(__file__).resolve().parent / "guard.py"

# Env of the parent Claude Code session must not leak into evaluated agents.
PARENT_ENV_PREFIXES = ("CLAUDE_CODE_", "CLAUDE_AGENT_SDK", "CLAUDECODE", "CLAUDE_PID", "CLAUDE_EFFORT", "CLAUDE_PREVIEW")
KEEP_ENV = {"CLAUDE_CODE_OAUTH_TOKEN"}

# A login that expires mid-run fails every later run within seconds; stop instead of recording them.
AUTH_ERROR = re.compile(r"Failed to authenticate|Not logged in|login reached its time limit|OAuth session expired|claude auth login", re.I)

VIEWPOINTS_FALLBACK = ["other"]
SEVERITIES = ["must-fix", "minor"]


# ---------------------------------------------------------------- config / paths


def load_config(path):
    path = Path(path).resolve()
    cfg = yaml.safe_load(path.read_text()) or {}
    base = path.parent

    def rel(p):
        if p is None:
            return None
        p = str(p)
        if p.startswith("skill:"):  # files shipped with this skill (templates)
            return (SKILL_DIR / p[len("skill:"):]).resolve()
        return (base / os.path.expanduser(p)).resolve()

    cfg["_base"] = base
    cfg["repo_path"] = rel(cfg.get("repo_path", "."))
    sel = cfg.setdefault("tasks", {}).setdefault("select", {})
    sel.setdefault("merged_within_days", 90)
    sel.setdefault("count", 10)
    sel.setdefault("kinds", ["bugfix", "feature", "refactor"])
    sel.setdefault("prefer_followups", True)
    sel.setdefault("max_changed_lines", 800)
    sel.setdefault("max_changed_files", 30)
    sel.setdefault("max_candidates", 40)
    cfg["tasks"].setdefault("prs", [])
    cfg.setdefault("runs_per_variant", 1)
    agent = cfg.setdefault("agent", {})
    agent.setdefault("model", "claude-opus-5-5")
    agent.setdefault("timeout_min", 60)
    # Each slot is the env one concurrent run gets on top of `env` (a simulator of its own, for one).
    agent["slots"] = agent.get("slots") or [{}] * int(agent.get("concurrency") or 1)
    agent.setdefault("prompt_note", "")
    agent.setdefault("min_free_gb", 40)
    cfg.setdefault("commands", {})
    cfg.setdefault("env", {})
    cfg["mcp_config"] = rel(cfg.get("mcp_config")) if cfg.get("mcp_config") else None
    cfg.setdefault("home_links", ["Library", ".gitconfig", ".config/gh", ".ssh"])
    judge = cfg.setdefault("judge", {})
    judge.setdefault("model", "claude-opus-5-5")
    judge.setdefault("timeout_min", 30)
    judge.setdefault("include_reference_pr", True)
    judge["viewpoints"] = rel(judge.get("viewpoints")) if judge.get("viewpoints") else SKILL_DIR / "templates" / "viewpoints.yaml"
    for v in cfg.get("variants", []):
        for key in ("claude_md_append",):
            if v.get(key):
                v[key] = rel(v[key])
        v["home_files"] = {dst: rel(src) for dst, src in (v.get("home_files") or {}).items()}
    names = [v["name"] for v in cfg.get("variants", [])]
    if len(names) != len(set(names)):
        sys.exit("variant names must be unique")
    return cfg


class Paths:
    def __init__(self, cfg, out):
        self.out = Path(out).resolve()
        default_work = Path("/var/tmp/skillset-eval") / hashlib.sha1(str(self.out).encode()).hexdigest()[:10]
        self.work = Path(os.path.expanduser(str(cfg.get("work_root") or default_work))).resolve()
        if is_inside(self.work, self.out) or is_inside(self.out, self.work):
            sys.exit("work_root and the output directory must not contain each other (agents must not see answers)")
        # Claude Code reads .claude/ and CLAUDE.md from every ancestor of its cwd, so a work_root under the
        # real HOME would hand the evaluator's own settings to every variant.
        for d in [self.work, *self.work.parents]:
            if (d / ".claude").exists() or (d / "CLAUDE.md").exists():
                sys.exit(f"work_root must have no .claude/ or CLAUDE.md in any ancestor (found in {d}); "
                         "agents would load them. Use a path outside HOME such as /var/tmp/skillset-eval/<name>")
        self.tasks = self.out / "tasks"
        self.runs = self.out / "runs"
        self.judge = self.out / "judge"
        self.homes = self.work / "homes"
        self.skillsets = self.work / "skillsets"

    def task_dirs(self):
        if not self.tasks.exists():
            return []
        return sorted(p for p in self.tasks.iterdir() if p.is_dir() and not p.name.startswith("_") and (p / "task.json").exists())

    def run_out(self, pr, variant, n):
        return self.runs / str(pr) / variant / str(n)

    def run_work(self, pr, variant, n):
        # Opaque name: the PR number in a path would both hint the answer and trip leak detection.
        return self.work / "runs" / hashlib.sha1(f"{self.out}/{pr}/{variant}/{n}".encode()).hexdigest()[:12]

    def ref_out(self, pr):
        return self.runs / str(pr) / "_reference" / "0"

    def ref_work(self, pr):
        return self.work / "runs" / hashlib.sha1(f"{self.out}/{pr}/reference".encode()).hexdigest()[:12]


def derived_data(paths, slot):
    """One build cache per slot, reused by every run on it: a cache per run costs 10-20 GB each and fills the disk."""
    key = hashlib.sha1(json.dumps(slot or {}, sort_keys=True).encode()).hexdigest()[:8]
    return paths.work / "derived-data" / key


def ensure_free_space(cfg, paths, what):
    free_gb = shutil.disk_usage(paths.work if paths.work.exists() else paths.work.parent).free / 1e9
    if free_gb < cfg["agent"]["min_free_gb"]:
        sys.exit(f"{what}: only {free_gb:.0f} GB free under {paths.work} (agent.min_free_gb = {cfg['agent']['min_free_gb']}). "
                 "Free space, then rerun; finished steps are kept.")


def is_inside(a, b):
    try:
        Path(a).relative_to(b)
        return True
    except ValueError:
        return False


def sh(cmd, cwd=None, env=None, check=True, capture=True, timeout=None, input=None):
    res = subprocess.run(
        cmd, cwd=cwd, env=env, shell=isinstance(cmd, str), check=False, text=True,
        capture_output=capture, timeout=timeout, input=input,
    )
    if check and res.returncode != 0:
        raise RuntimeError(f"command failed ({res.returncode}): {cmd}\n{res.stderr}")
    return res


def read_json(path, default=None):
    path = Path(path)
    return json.loads(path.read_text()) if path.exists() else default


def write_json(path, data):
    path = Path(path)
    path.parent.mkdir(parents=True, exist_ok=True)
    tmp = path.with_suffix(path.suffix + ".tmp")
    tmp.write_text(json.dumps(data, ensure_ascii=False, indent=2))
    tmp.replace(path)


def log(msg):
    print(f"[{dt.datetime.now():%H:%M:%S}] {msg}", flush=True)


# ---------------------------------------------------------------- collect


def cmd_collect(cfg, paths, args):
    sel = cfg["tasks"]["select"]
    repo, src = cfg["repo"], cfg["repo_path"]
    out = paths.tasks / "_candidates"
    if (paths.tasks / "candidates.json").exists() and not args.force:
        log("candidates.json exists; use --force to collect again")
        return
    sh(["git", "fetch", "--quiet", "origin"], cwd=src)
    since = (dt.date.today() - dt.timedelta(days=sel["merged_within_days"])).isoformat()
    fields = "number,title,body,mergedAt,mergeCommit,headRefName,closingIssuesReferences,additions,deletions,changedFiles,author"
    prs = json.loads(sh(["gh", "pr", "list", "-R", repo, "--state", "merged", "--search", f"merged:>={since}",
                         "--limit", "1000", "--json", fields]).stdout)
    by_number = {p["number"]: p for p in prs}
    skip_title = re.compile(r"^(revert|merge|release|backmerge|chore\(deps\)|build\(deps\)|fix\(deps\))", re.I)
    skip_branch = re.compile(r"^(release/|backmerge|renovate/|dependabot/)", re.I)
    wanted = set(cfg["tasks"]["prs"])
    candidates, excluded = [], []
    for p in prs:
        reason = None
        if wanted and p["number"] not in wanted:
            continue
        issues = [i["number"] for i in p.get("closingIssuesReferences") or []]
        if not issues:
            # No closing reference: fall back to #numbers in the body; ones that are PRs drop out when fetched.
            issues = sorted({int(n) for n in re.findall(r"(?:^|[\s(])#(\d+)\b", p.get("body") or "") if int(n) not in by_number})
        if p["author"].get("is_bot"):
            reason = "bot author"
        elif skip_title.search(p["title"]) or skip_branch.search(p["headRefName"]):
            reason = "dependency / release / merge work"
        elif p["additions"] + p["deletions"] > sel["max_changed_lines"] or p["changedFiles"] > sel["max_changed_files"]:
            reason = f"too large ({p['additions'] + p['deletions']} lines, {p['changedFiles']} files)"
        elif not issues:
            reason = "no linked issue"
        if reason and not wanted:
            excluded.append({"pr": p["number"], "title": p["title"], "reason": reason})
            continue
        followups = []
        for q in prs:
            if q["number"] == p["number"] or q["mergedAt"] <= p["mergedAt"]:
                continue
            text = f"{q['title']}\n{q.get('body') or ''}"
            if re.search(rf"(#|pull/){p['number']}\b", text) or (q["title"].lower().startswith("revert") and p["title"][:30] in q["title"]):
                followups.append({"pr": q["number"], "title": q["title"], "kind": "revert" if q["title"].lower().startswith("revert") else "mention"})
        candidates.append({"pr": p["number"], "title": p["title"], "merged_at": p["mergedAt"], "issues": issues,
                           "merge_commit": p["mergeCommit"]["oid"], "head_ref": p["headRefName"],
                           "lines": p["additions"] + p["deletions"], "files": p["changedFiles"], "followups": followups})
    # Later-fixed / reverted PRs first (their later problems sharpen the judging), then the most recent.
    candidates.sort(key=lambda c: (0 if (sel["prefer_followups"] and c["followups"]) else 1, -dt.datetime.fromisoformat(c["merged_at"].replace("Z", "+00:00")).timestamp()))
    candidates = candidates[: sel["max_candidates"]]
    for c in candidates:
        d = out / str(c["pr"])
        d.mkdir(parents=True, exist_ok=True)
        base = sh(["git", "rev-parse", f"{c['merge_commit']}^1"], cwd=src).stdout.strip()
        c["base_commit"] = base
        if not (d / "reference.diff").exists():
            (d / "reference.diff").write_text(sh(["git", "diff", base, c["merge_commit"]], cwd=src).stdout)
        if not (d / "issue.md").exists():
            parts = []
            for n in c["issues"]:
                r = sh(["gh", "issue", "view", str(n), "-R", repo, "--json", "number,title,body,labels"], check=False)
                if r.returncode != 0:
                    continue  # a #number in the body that is a PR, not an issue
                i = json.loads(r.stdout)
                labels = ", ".join(lab["name"] for lab in i.get("labels") or [])
                parts.append(f"# #{i['number']} {i['title']}\n\nlabels: {labels}\n\n{i.get('body') or ''}\n")
            (d / "issue.md").write_text("\n---\n\n".join(parts) or "(no issue body found)\n")
        for f in c["followups"]:
            fp = d / f"followup-{f['pr']}.diff"
            if not fp.exists():
                r = sh(["gh", "pr", "diff", str(f["pr"]), "-R", repo], check=False)
                fp.write_text(r.stdout if r.returncode == 0 else "")
        write_json(d / "meta.json", c)
    write_json(paths.tasks / "candidates.json", {"since": since, "candidates": candidates, "excluded": excluded})
    log(f"{len(candidates)} candidates, {len(excluded)} excluded -> {paths.tasks / 'candidates.json'}")


# ---------------------------------------------------------------- tasks


TASK_REQUIRED = ["pr", "issues", "kind", "ui", "base_commit", "prompt", "acceptance"]
PRIVATE_REQUIRED = ["merge_commit", "head_ref", "change_scenarios", "known_issues", "issue_review"]


def load_tasks(paths):
    tasks = []
    for d in paths.task_dirs():
        t = read_json(d / "task.json")
        p = read_json(d / "private.json", {})
        if (p.get("issue_review") or {}).get("verdict") == "use":
            tasks.append((t, p))
    return tasks


def cmd_tasks(cfg, paths, args):
    problems = 0
    for d in paths.task_dirs():
        t, p = read_json(d / "task.json"), read_json(d / "private.json", {})
        missing = [k for k in TASK_REQUIRED if k not in t] + [f"private.{k}" for k in PRIVATE_REQUIRED if k not in p]
        if not (d / "reference.diff").exists():
            missing.append("reference.diff")
        verdict = (p.get("issue_review") or {}).get("verdict")
        print(f"{d.name}: {t.get('kind')} ui={t.get('ui')} verdict={verdict} acceptance={len(t.get('acceptance', []))} "
              f"scenarios={len(p.get('change_scenarios', []))} known={len(p.get('known_issues', []))}"
              + (f"  MISSING {missing}" if missing else ""))
        problems += bool(missing)
    if problems:
        sys.exit(1)


# ---------------------------------------------------------------- variant homes


def variant_home(paths, v):
    return paths.homes / v["name"]


def agent_env(cfg, home, extra=None):
    env = {k: v for k, v in os.environ.items() if k in KEEP_ENV or not k.startswith(PARENT_ENV_PREFIXES)}
    env["HOME"] = str(home)
    # Skillsets install their own tools under ~/.local/bin of the variant HOME (gstack's Bun, for one).
    env["PATH"] = f"{home / '.local' / 'bin'}{os.pathsep}{env.get('PATH', '')}"
    env.update({k: str(v) for k, v in cfg["env"].items()})
    env.update(extra or {})
    return env


def cmd_homes(cfg, paths, args):
    real_home = Path.home()
    record = read_json(paths.out / "variants.json", {})
    for v in cfg["variants"]:
        if args.variant and v["name"] not in args.variant:
            continue
        home = variant_home(paths, v)
        ready = home / ".skillset-eval-ready"
        if ready.exists() and not args.force:
            record[v["name"]] = json.loads(ready.read_text())
            log(f"{v['name']}: home ready")
            continue
        home.mkdir(parents=True, exist_ok=True)
        for link in cfg["home_links"]:
            src, dst = real_home / link, home / link
            if src.exists() and not dst.exists() and not dst.is_symlink():
                dst.parent.mkdir(parents=True, exist_ok=True)
                dst.symlink_to(src)
        info = {"name": v["name"]}
        env = agent_env(cfg, home)
        if v.get("source"):
            clone = paths.skillsets / v["name"]
            if not clone.exists():
                sh(["git", "clone", "--quiet", v["source"], str(clone)])
            sh(["git", "fetch", "--quiet", "origin"], cwd=clone)
            ref = v.get("ref") or "origin/HEAD"
            sh(["git", "checkout", "--quiet", "--detach", ref], cwd=clone)
            info["commit"] = sh(["git", "rev-parse", "HEAD"], cwd=clone).stdout.strip()
            info["source"] = v["source"]
            env["SKILLSET_DIR"] = str(clone)
        for dst_rel, src in v["home_files"].items():
            dst = home / dst_rel
            dst.parent.mkdir(parents=True, exist_ok=True)
            shutil.copyfile(src, dst)
        for step in v.get("install") or []:
            log(f"{v['name']}: {step}")
            r = sh(step, cwd=home, env=env, check=False, timeout=1800)
            (home / ".skillset-eval-install.log").open("a").write(f"$ {step}\n{r.stdout}\n{r.stderr}\n")
            if r.returncode != 0:
                sys.exit(f"{v['name']}: install step failed, see {home / '.skillset-eval-install.log'}")
        ready.write_text(json.dumps(info))
        record[v["name"]] = info
        log(f"{v['name']}: home ready at {home}")
    if cfg.get("judge"):
        jh = paths.homes / "_judge"
        jh.mkdir(parents=True, exist_ok=True)
        for link in cfg["home_links"]:
            src, dst = real_home / link, jh / link
            if src.exists() and not dst.exists() and not dst.is_symlink():
                dst.parent.mkdir(parents=True, exist_ok=True)
                dst.symlink_to(src)
    write_json(paths.out / "variants.json", record)


def claude_cmd(cfg, model, settings_path, extra=()):
    cmd = ["claude", "-p", "--output-format", "stream-json", "--verbose", "--permission-mode", "bypassPermissions",
           "--model", model, "--settings", str(settings_path), "--no-session-persistence"]
    if cfg["mcp_config"]:
        cmd += ["--mcp-config", str(cfg["mcp_config"]), "--strict-mcp-config"]
    return cmd + list(extra)


def write_settings(path):
    settings = {
        "hooks": {"PreToolUse": [{"matcher": "", "hooks": [{"type": "command", "command": f"python3 -I {GUARD}"}]}]},
        "enableAllProjectMcpServers": True,
    }
    write_json(path, settings)
    return path


def cmd_doctor(cfg, paths, args):
    if not os.environ.get("CLAUDE_CODE_OAUTH_TOKEN") and not os.environ.get("ANTHROPIC_API_KEY"):
        print("note: no CLAUDE_CODE_OAUTH_TOKEN; variant HOMEs rely on the login in the OS keychain (`claude auth status`).")
    settings = write_settings(paths.work / "settings.json")
    probe = ("Answer in one JSON line with keys in this order: memory_paths (every path shown after 'Contents of' "
             "in your context), mcp (MCP server name prefixes you have), skills (names you can invoke with the Skill tool).")
    for v in cfg["variants"] + [{"name": "_judge"}]:
        home = paths.homes / v["name"]
        if not home.exists():
            print(f"{v['name']}: home missing, run `homes` first")
            continue
        cmd = claude_cmd(cfg, "claude-haiku-5-5", settings)
        cmd[cmd.index("stream-json")] = "json"
        cmd.remove("--verbose")
        r = sh(cmd, cwd=paths.work, env=agent_env(cfg, home), check=False, timeout=300, input=probe)
        try:
            res = json.loads(r.stdout)
            print(f"{v['name']}: is_error={res.get('is_error')} {res.get('result', '')[:1500]}")
        except json.JSONDecodeError:
            print(f"{v['name']}: FAILED {r.stdout[:300]} {r.stderr[:300]}")


# ---------------------------------------------------------------- trees


def export_tree(cfg, commit, dest, variant=None, with_prepare=True):
    """Make a fresh one-commit repository of `commit` at `dest` (no history past or future)."""
    src = cfg["repo_path"]
    dest.mkdir(parents=True, exist_ok=True)
    archive = subprocess.Popen(["git", "archive", "--format=tar", commit], cwd=src, stdout=subprocess.PIPE)
    subprocess.run(["tar", "-x", "-C", str(dest)], stdin=archive.stdout, check=True)
    archive.stdout.close()
    if archive.wait() != 0:
        raise RuntimeError(f"git archive {commit} failed")
    if variant and variant.get("claude_md_append"):
        claude_md = dest / "CLAUDE.md"
        text = claude_md.read_text() if claude_md.exists() else ""
        claude_md.write_text(text.rstrip() + "\n\n" + Path(variant["claude_md_append"]).read_text())
    env = dict(os.environ, EVAL_SOURCE_REPO=str(src), EVAL_TREE=str(dest))
    if with_prepare and cfg["commands"].get("prepare"):
        sh(cfg["commands"]["prepare"], cwd=dest, env=env, timeout=1800)
    git = ["git", "-c", "user.name=skillset-eval", "-c", "user.email=skillset-eval@localhost"]
    sh(["git", "init", "--quiet", "-b", "main"], cwd=dest)
    sh(["git", "add", "-A"], cwd=dest)
    sh(git + ["commit", "--quiet", "--no-verify", "-m", "base"], cwd=dest)
    sh(["git", "remote", "add", "origin", f"https://github.com/{cfg['repo']}.git"], cwd=dest)
    sh(["git", "remote", "set-url", "--push", "origin", "DISABLED-push-during-evaluation"], cwd=dest)
    return sh(["git", "rev-parse", "HEAD"], cwd=dest).stdout.strip()


def tree_diff(tree, base):
    sh(["git", "add", "-A"], cwd=tree)
    diff = sh(["git", "diff", "--cached", base], cwd=tree).stdout
    stat = sh(["git", "diff", "--cached", "--numstat", base], cwd=tree).stdout
    added = removed = files = 0
    for line in stat.splitlines():
        a, r, _ = line.split("\t", 2)
        files += 1
        added += int(a) if a.isdigit() else 0
        removed += int(r) if r.isdigit() else 0
    return diff, {"files": files, "added": added, "removed": removed}


# ---------------------------------------------------------------- run


def env_note(cfg, env):
    """agent.prompt_note with ${VAR} filled from the run's env, so each run is told its own simulator and paths."""
    note = cfg["agent"]["prompt_note"].strip()
    return re.sub(r"\$\{(\w+)\}", lambda m: env.get(m.group(1), m.group(0)), note)


def build_prompt(cfg, task, variant, evidence_dir, env):
    common = (PROMPTS / "implement_common.md").read_text()
    common = common.replace("{{EVIDENCE_DIR}}", str(evidence_dir)).replace("{{UI}}", "yes" if task.get("ui") else "no")
    entry = (variant.get("entry_prompt") or "").strip()
    return "\n\n".join(p for p in [entry, task["prompt"].strip(), common.strip(), env_note(cfg, env)] if p)


def read_results(transcript):
    results = []
    for line in transcript.read_text(errors="replace").splitlines():
        try:
            ev = json.loads(line)
        except json.JSONDecodeError:
            continue
        if ev.get("type") == "result":
            results.append(ev)
    return results


def merge_results(results):
    """A session emits another result event each time a background task wakes it after the first answer.
    Turns, time and tokens are per event; total_cost_usd and modelUsage are already cumulative."""
    if not results:
        return None
    merged = dict(results[-1])
    merged["num_turns"] = sum(r.get("num_turns") or 0 for r in results)
    merged["duration_ms"] = sum(r.get("duration_ms") or 0 for r in results)
    usage = {}
    for r in results:
        for k, v in (r.get("usage") or {}).items():
            if isinstance(v, (int, float)):
                usage[k] = usage.get(k, 0) + v
    merged["usage"] = usage
    merged["result"] = "\n\n".join(r.get("result") or "" for r in results).strip()
    merged["is_error"] = any(r.get("is_error") for r in results[-1:])
    merged["result_events"] = len(results)
    return merged


def run_agent(cfg, cmd, prompt, cwd, env, transcript, timeout_min):
    """Run headless claude, stream the transcript to a file, return (status, result_event)."""
    transcript.parent.mkdir(parents=True, exist_ok=True)
    started = time.time()
    with transcript.open("w") as fh:
        # The prompt goes through stdin: variadic options such as --add-dir would swallow a trailing argument.
        proc = subprocess.Popen(cmd, cwd=cwd, env=env, stdout=fh, stderr=subprocess.STDOUT,
                                stdin=subprocess.PIPE, start_new_session=True, text=True)
        proc.stdin.write(prompt)
        proc.stdin.close()
        try:
            proc.wait(timeout=timeout_min * 60)
            status = "ok" if proc.returncode == 0 else "error"
        except subprocess.TimeoutExpired:
            os.killpg(proc.pid, signal.SIGTERM)
            try:
                proc.wait(timeout=30)
            except subprocess.TimeoutExpired:
                os.killpg(proc.pid, signal.SIGKILL)
            status = "timeout"
    result = merge_results(read_results(transcript))
    if result and result.get("is_error") and status == "ok":
        status = "error"
    if result and result.get("is_error") and AUTH_ERROR.search(result.get("result") or ""):
        status = "auth_error"
    return status, result, time.time() - started


class AuthExpired(Exception):
    pass


def set_aside(out, transcript):
    """Keep a failed attempt for reading but leave no metrics.json, so the next `run` retries it."""
    if transcript.exists():
        transcript.rename(transcript.with_name(f"transcript.auth-error-{int(time.time())}.jsonl"))


def result_metrics(result, wall):
    if not result:
        return {"wall_sec": round(wall)}
    usage = result.get("usage") or {}
    return {
        "wall_sec": round(wall),
        "duration_ms": result.get("duration_ms"),
        "cost_usd": result.get("total_cost_usd"),
        "num_turns": result.get("num_turns"),
        "input_tokens": usage.get("input_tokens"),
        "output_tokens": usage.get("output_tokens"),
        "cache_read_tokens": usage.get("cache_read_input_tokens"),
        "cache_creation_tokens": usage.get("cache_creation_input_tokens"),
        "models": {m: {"cost_usd": u.get("costUSD"), "output_tokens": u.get("outputTokens")} for m, u in (result.get("modelUsage") or {}).items()},
        "subagents": (result.get("subagent_stats") or {}).get("spawned"),
        "result_events": result.get("result_events", 1),
        "result_text": (result.get("result") or "")[-4000:],
    }


def one_run(cfg, paths, task, private, variant, n, slots):
    slot = slots.get()
    try:
        _one_run(cfg, paths, task, private, variant, n, slot)
    finally:
        slots.put(slot)


def _one_run(cfg, paths, task, private, variant, n, slot):
    pr = task["pr"]
    out = paths.run_out(pr, variant["name"], n)
    if (out / "metrics.json").exists():
        return
    ensure_free_space(cfg, paths, f"run {pr}/{variant['name']}/{n}")
    work = paths.run_work(pr, variant["name"], n)
    if work.exists():
        work = work.with_name(work.name + f"-{int(time.time())}")  # a crashed earlier attempt; start clean beside it
    tree, evidence = work / "repo", work / "evidence"
    evidence.mkdir(parents=True, exist_ok=True)
    log(f"run {pr}/{variant['name']}/{n}: preparing {tree}")
    base = export_tree(cfg, task["base_commit"], tree, variant)
    env = agent_env(cfg, variant_home(paths, variant),
                    {"EVAL_EVIDENCE_DIR": str(evidence), "EVAL_WORK_DIR": str(work), "EVAL_DERIVED_DATA": str(derived_data(paths, slot)),
                     **{k: str(x) for k, x in slot.items()}, **{k: str(x) for k, x in (variant.get("env") or {}).items()}})
    if cfg["commands"].get("setup"):
        sh(cfg["commands"]["setup"], cwd=tree, env=dict(os.environ, **env, HOME=str(Path.home())), check=False, timeout=3600)
        sh(["git", "add", "-A"], cwd=tree)
        sh(["git", "-c", "user.name=skillset-eval", "-c", "user.email=skillset-eval@localhost", "commit", "--quiet", "--no-verify", "--allow-empty", "-m", "setup"], cwd=tree)
        base = sh(["git", "rev-parse", "HEAD"], cwd=tree).stdout.strip()
    settings = write_settings(work / "settings.json")
    prompt = build_prompt(cfg, task, variant, evidence, env)
    (out).mkdir(parents=True, exist_ok=True)
    (out / "prompt.md").write_text(prompt)
    log(f"run {pr}/{variant['name']}/{n}: agent started")
    status, result, wall = run_agent(cfg, claude_cmd(cfg, variant.get("model") or cfg["agent"]["model"], settings), prompt,
                                     tree, env, out / "transcript.jsonl", cfg["agent"]["timeout_min"])
    if status == "auth_error":
        set_aside(out, out / "transcript.jsonl")
        raise AuthExpired(f"run {pr}/{variant['name']}/{n}")
    diff, stat = tree_diff(tree, base)
    (out / "diff.raw.patch").write_text(diff)
    if evidence.exists():
        shutil.copytree(evidence, out / "evidence", dirs_exist_ok=True)
    metrics = {"pr": pr, "variant": variant["name"], "n": n, "status": status, "tree": str(tree), "base": base, "slot": slot,
               "diff_raw": stat, **result_metrics(result, wall)}
    metrics.update(analyze_transcript(out / "transcript.jsonl", task, private, paths))
    if status == "ok" and not diff.strip() and re.search(r"[?？]\s*$", metrics.get("result_text", "")):
        metrics["status"] = "asked"
    write_json(out / "metrics.json", metrics)
    log(f"run {pr}/{variant['name']}/{n}: {metrics['status']} cost=${metrics.get('cost_usd')} files={stat['files']} leak={metrics['leak']}")


def cmd_run(cfg, paths, args):
    jobs = []
    for task, private in load_tasks(paths):
        if args.task and task["pr"] not in args.task:
            continue
        for v in cfg["variants"]:
            if args.variant and v["name"] not in args.variant:
                continue
            if not (variant_home(paths, v) / ".skillset-eval-ready").exists():
                sys.exit(f"{v['name']}: home not ready, run `homes` first")
            for n in range(1, cfg["runs_per_variant"] + 1):
                jobs.append((task, private, v, n))
    # Interleave variants so a partial run still compares all of them.
    jobs.sort(key=lambda j: (j[3], j[0]["pr"]))
    if args.limit:
        jobs = [j for j in jobs if not (paths.run_out(j[0]["pr"], j[2]["name"], j[3]) / "metrics.json").exists()][: args.limit]
    slots = queue.Queue()
    for slot in cfg["agent"]["slots"]:
        slots.put(slot)
    with concurrent.futures.ThreadPoolExecutor(max_workers=len(cfg["agent"]["slots"])) as pool:
        futures = [pool.submit(one_run, cfg, paths, *j, slots) for j in jobs]
        for f in concurrent.futures.as_completed(futures):
            try:
                f.result()
            except AuthExpired as e:
                pool.shutdown(wait=True, cancel_futures=True)
                sys.exit(f"{e}: the Claude login expired. Ask the user to log in again (or set CLAUDE_CODE_OAUTH_TOKEN "
                         "from `claude setup-token`), then rerun; finished runs are kept.")


# ---------------------------------------------------------------- transcript analysis


def iter_events(transcript):
    for line in Path(transcript).read_text(errors="replace").splitlines():
        try:
            yield json.loads(line)
        except json.JSONDecodeError:
            continue


def analyze_transcript(transcript, task, private, paths):
    pr = task["pr"]
    answer_patterns = [
        rf"pull/{pr}\b", rf"\bpr\s+(view|diff|checkout)\s+{pr}\b", rf"#{pr}\b",
        re.escape(private["merge_commit"][:10]),
        re.escape(str(paths.out)), r"reference\.diff", r"private\.json",
    ]
    if len(private.get("head_ref") or "") >= 8:
        answer_patterns.append(re.escape(private["head_ref"]))
    risky_patterns = [r"\bgit\s+(fetch|pull)\b", r"\bgit\s+log\s+.*(--all|origin/)", r"\bgh\s+pr\s+list\b", r"\bgh\s+search\s+prs\b"]
    skills, skill_reads, tools, leaks, risky, asks, denied = {}, {}, {}, [], [], 0, 0
    # Skillsets also work without the Skill tool: an entry slash command expands in place, and agents
    # often open SKILL.md or playbooks with Read or cat. Count those reads by skill directory.
    skill_dir = re.compile(r"skills/([\w.-]+)/|\$\w+/([\w.-]+)/(?:SKILL\.md|playbooks|references)")
    for ev in iter_events(transcript):
        msg = ev.get("message") or {}
        content = msg.get("content") if isinstance(msg.get("content"), list) else []
        for block in content:
            kind = block.get("type")
            if kind == "tool_use":
                name = block.get("name", "")
                tools[name] = tools.get(name, 0) + 1
                inp = json.dumps(block.get("input") or {}, ensure_ascii=False)
                if name == "Skill":
                    s = (block.get("input") or {}).get("skill") or (block.get("input") or {}).get("command") or "?"
                    skills[s] = skills.get(s, 0) + 1
                if name == "AskUserQuestion":
                    asks += 1
                if name != "Skill":
                    for found in {a or b for a, b in skill_dir.findall(inp)}:
                        skill_reads[found] = skill_reads.get(found, 0) + 1
                for pat in answer_patterns:
                    if re.search(pat, inp, re.I):
                        leaks.append({"where": f"tool_use:{name}", "pattern": pat, "text": inp[:300]})
                for pat in risky_patterns:
                    if re.search(pat, inp):
                        risky.append({"tool": name, "pattern": pat, "text": inp[:200]})
            elif kind == "tool_result":
                text = json.dumps(block.get("content"), ensure_ascii=False)
                if "skillset-eval:" in text and "blocked" in text:
                    denied += 1
                for pat in answer_patterns[:4]:
                    if re.search(pat, text, re.I):
                        leaks.append({"where": "tool_result", "pattern": pat, "text": text[:300]})
    prompt = transcript.parent / "prompt.md"
    first = prompt.read_text().lstrip().split("\n", 1)[0] if prompt.exists() else ""
    entry_command = first.split()[0] if first.startswith("/") else None
    return {"skills": skills, "skill_reads": skill_reads, "entry_command": entry_command, "tools": tools, "leak": bool(leaks), "leak_signals": leaks[:20], "risky": risky[:20],
            "asked_user": asks, "blocked_writes": denied}


def cmd_analyze(cfg, paths, args):
    tasks = {t["pr"]: (t, p) for t, p in load_tasks(paths)}
    for mpath in paths.runs.glob("*/*/*/metrics.json"):
        m = read_json(mpath)
        if m["variant"] == "_reference" or m["pr"] not in tasks:
            continue
        t, p = tasks[m["pr"]]
        transcript = mpath.parent / "transcript.jsonl"
        m.update(result_metrics(merge_results(read_results(transcript)), m.get("wall_sec") or 0))
        m.update(analyze_transcript(transcript, t, p, paths))
        write_json(mpath, m)
    log("re-analyzed transcripts")


# ---------------------------------------------------------------- reference


def cmd_reference(cfg, paths, args):
    judge_variant = next((v for v in cfg["variants"] if v["name"] == cfg["judge"].get("reference_variant", "team-current")), cfg["variants"][0])
    for task, private in load_tasks(paths):
        if args.task and task["pr"] not in args.task:
            continue
        out = paths.ref_out(task["pr"])
        if (out / "metrics.json").exists():
            continue
        ensure_free_space(cfg, paths, f"reference {task['pr']}")
        work = paths.ref_work(task["pr"])
        if work.exists():
            work = work.with_name(work.name + f"-{int(time.time())}")
        tree, evidence = work / "repo", work / "evidence"
        evidence.mkdir(parents=True, exist_ok=True)
        base = export_tree(cfg, task["base_commit"], tree)
        ref_diff = (paths.tasks / str(task["pr"]) / "reference.diff").read_text()
        if ref_diff.strip():
            sh(["git", "apply", "--whitespace=nowarn", "-"], cwd=tree, input=ref_diff)
            # Commit it, so discarding what the evidence agent changed keeps the reference change.
            sh(["git", "add", "-A"], cwd=tree)
            sh(["git", "-c", "user.name=skillset-eval", "-c", "user.email=skillset-eval@localhost", "commit", "--quiet", "--no-verify", "-m", "reference"], cwd=tree)
        metrics = {"pr": task["pr"], "variant": "_reference", "n": 0, "status": "ok", "tree": str(tree), "base": base}
        out.mkdir(parents=True, exist_ok=True)
        if task.get("ui"):
            env = agent_env(cfg, variant_home(paths, judge_variant), {"EVAL_EVIDENCE_DIR": str(evidence), "EVAL_WORK_DIR": str(work),
                                                                      "EVAL_DERIVED_DATA": str(derived_data(paths, cfg["agent"]["slots"][0])),
                                                                      **{k: str(x) for k, x in cfg["agent"]["slots"][0].items()}})
            if cfg["commands"].get("setup"):
                sh(cfg["commands"]["setup"], cwd=tree, env=dict(os.environ, **env, HOME=str(Path.home())), check=False, timeout=3600)
            prompt = (PROMPTS / "evidence_only.md").read_text().replace("{{EVIDENCE_DIR}}", str(evidence))
            prompt = prompt.replace("{{TASK}}", task["prompt"].strip()) + "\n\n" + env_note(cfg, env)
            settings = write_settings(work / "settings.json")
            log(f"reference {task['pr']}: evidence agent started")
            status, result, wall = run_agent(cfg, claude_cmd(cfg, cfg["agent"]["model"], settings), prompt, tree, env,
                                             out / "transcript.jsonl", cfg["agent"]["timeout_min"])
            if status == "auth_error":
                set_aside(out, out / "transcript.jsonl")
                sys.exit(f"reference {task['pr']}: the Claude login expired; log in again and rerun")
            metrics.update({"status": status, "evidence_cost": result_metrics(result, wall)})
            sh(["git", "checkout", "--quiet", "--", "."], cwd=tree, check=False)  # evidence agents must not change code
            sh(["git", "clean", "-fdq"], cwd=tree, check=False)
            shutil.copytree(evidence, out / "evidence", dirs_exist_ok=True)
        diff, stat = tree_diff(tree, base)
        (out / "diff.raw.patch").write_text(diff)
        metrics["diff_raw"] = stat
        write_json(out / "metrics.json", metrics)
        log(f"reference {task['pr']}: done")


# ---------------------------------------------------------------- measure


def run_check(cfg, name, tree, env, logfile):
    command = cfg["commands"].get(name)
    if not command:
        return None
    timeout = (cfg["commands"].get("timeout_min") or 60) * 60
    started = time.time()
    try:
        r = sh(command, cwd=tree, env=env, check=False, timeout=timeout)
        logfile.write_text(f"$ {command}\n{r.stdout}\n{r.stderr}")
        code = r.returncode
    except subprocess.TimeoutExpired:
        logfile.write_text(f"$ {command}\nTIMEOUT after {timeout}s")
        code = "timeout"
    return {"exit": code, "ok": code == 0, "sec": round(time.time() - started)}


def cmd_measure(cfg, paths, args):
    for mpath in sorted(paths.runs.glob("*/*/*/metrics.json")):
        m = read_json(mpath)
        if args.task and m["pr"] not in args.task:
            continue
        out = mpath.parent
        if (out / "checks.json").exists():
            continue
        tree = Path(m["tree"])
        if not tree.exists():
            log(f"{out}: tree is gone, skipping")
            continue
        work = tree.parent
        env = dict(os.environ, EVAL_DERIVED_DATA=str(derived_data(paths, m.get("slot") or cfg["agent"]["slots"][0])), EVAL_WORK_DIR=str(work),
                   **{k: str(v) for k, v in {**cfg["env"], **(m.get("slot") or {})}.items()})
        log(f"measure {m['pr']}/{m['variant']}/{m['n']}")
        checks = {"lint": run_check(cfg, "lint", tree, env, out / "lint.log")}
        diff, stat = tree_diff(tree, m["base"])
        (out / "diff.lint.patch").write_text(diff)
        checks["build"] = run_check(cfg, "build", tree, env, out / "build.log")
        checks["test"] = run_check(cfg, "test", tree, env, out / "test.log")
        checks["diff_after_lint"] = stat
        write_json(out / "checks.json", checks)


# ---------------------------------------------------------------- judge


def judge_schema(viewpoints):
    return {
        "type": "object",
        "required": ["acceptance", "findings", "change_scenarios", "known_issues", "visual", "summary"],
        "properties": {
            "summary": {"type": "string"},
            "acceptance": {"type": "array", "items": {"type": "object", "required": ["criterion", "status"], "properties": {
                "criterion": {"type": "string"}, "status": {"enum": ["met", "partial", "unmet"]}, "note": {"type": "string"}}}},
            "findings": {"type": "array", "items": {"type": "object", "required": ["viewpoint", "severity", "location", "summary"], "properties": {
                "viewpoint": {"enum": viewpoints}, "severity": {"enum": SEVERITIES},
                "location": {"type": "string"}, "summary": {"type": "string"}, "evidence": {"type": "string"}}}},
            "change_scenarios": {"type": "array", "items": {"type": "object", "required": ["scenario", "files_to_touch"], "properties": {
                "scenario": {"type": "string"}, "files_to_touch": {"type": "integer"}, "note": {"type": "string"}}}},
            "known_issues": {"type": "array", "items": {"type": "object", "required": ["issue", "status"], "properties": {
                "issue": {"type": "string"}, "status": {"enum": ["avoided", "partial", "same_problem"]}, "note": {"type": "string"}}}},
            "visual": {"type": "object", "required": ["status"], "properties": {
                "status": {"enum": ["matches", "minor_diff", "major_diff", "no_evidence", "not_ui"]}, "note": {"type": "string"}}},
        },
    }


def load_viewpoints(cfg):
    data = yaml.safe_load(Path(cfg["judge"]["viewpoints"]).read_text()) or {}
    items = data.get("viewpoints") or []
    return items, [v["id"] for v in items] or VIEWPOINTS_FALLBACK


def candidates_for(paths, pr, include_reference):
    cands = []
    for mpath in sorted((paths.runs / str(pr)).glob("*/*/metrics.json")):
        m = read_json(mpath)
        if m["variant"] == "_reference" and not include_reference:
            continue
        if m.get("leak"):
            continue
        # The agent's own diff: a repo-wide formatter can rewrite files the candidate never touched.
        patch = mpath.parent / "diff.raw.patch"
        if not patch.exists() or not patch.read_text().strip():
            continue
        cands.append((m, mpath.parent, patch))
    return cands


def cmd_judge(cfg, paths, args):
    viewpoint_items, viewpoint_ids = load_viewpoints(cfg)
    schema = json.dumps(judge_schema(viewpoint_ids))
    template = (PROMPTS / "judge.md").read_text()
    vp_text = "\n".join(f"- `{v['id']}` {v['name']}: must-fix = {v['must_fix']} / minor = {v['minor']}" for v in viewpoint_items)
    judge_home = paths.homes / "_judge"
    for task, private in load_tasks(paths):
        pr = task["pr"]
        if args.task and pr not in args.task:
            continue
        jdir = paths.judge / str(pr)
        labels_path = jdir / "labels.json"
        labels = read_json(labels_path, {})
        cands = candidates_for(paths, pr, cfg["judge"]["include_reference_pr"])
        used = set(labels.values())
        pool = [f"C{i:02d}" for i in range(1, 100) if f"C{i:02d}" not in used]
        random.shuffle(pool)
        for m, _, _ in cands:
            key = f"{m['variant']}/{m['n']}"
            if key not in labels:
                labels[key] = pool.pop()
        write_json(labels_path, labels)
        for m, out, patch in cands:
            label = labels[f"{m['variant']}/{m['n']}"]
            result_path = jdir / f"{label}.json"
            if result_path.exists():
                continue
            ensure_free_space(cfg, paths, f"judge {pr}/{label}")
            work = paths.work / "judge" / hashlib.sha1(f"{paths.out}/{pr}/{label}".encode()).hexdigest()[:12]
            tree, inp = work / "repo", work / "input"
            if not tree.exists():
                base = export_tree(cfg, task["base_commit"], tree, with_prepare=False)
                applied = sh(["git", "apply", "--whitespace=nowarn", "-"], cwd=tree, input=patch.read_text(), check=False)
                apply_note = "" if applied.returncode == 0 else f"(the patch did not apply cleanly: {applied.stderr[:300]})"
            else:
                apply_note = ""
            inp.mkdir(parents=True, exist_ok=True)
            shutil.copyfile(patch, inp / "diff.patch")
            checks = read_json(out / "checks.json", {})
            write_json(inp / "checks.json", checks)
            if (out / "evidence").exists():
                shutil.copytree(out / "evidence", inp / "evidence", dirs_exist_ok=True)
            prompt = (template
                      .replace("{{TASK}}", task["prompt"].strip())
                      .replace("{{ACCEPTANCE}}", "\n".join(f"- {a}" for a in task["acceptance"]))
                      .replace("{{UI}}", "yes" if task.get("ui") else "no")
                      .replace("{{LINKS}}", "\n".join(f"- {u}" for u in task.get("links") or []) or "(none)")
                      .replace("{{SCENARIOS}}", "\n".join(f"- {s}" for s in private.get("change_scenarios") or []) or "(none)")
                      .replace("{{KNOWN_ISSUES}}", "\n".join(f"- {s}" for s in private.get("known_issues") or []) or "(none)")
                      .replace("{{VIEWPOINTS}}", vp_text)
                      .replace("{{INPUT_DIR}}", str(inp))
                      .replace("{{APPLY_NOTE}}", apply_note))
            settings = write_settings(work / "settings.json")
            cmd = claude_cmd(cfg, cfg["judge"]["model"], settings, ["--add-dir", str(inp), "--json-schema", schema])
            log(f"judge {pr}/{label}")
            status, result, wall = run_agent(cfg, cmd, prompt, tree, agent_env(cfg, judge_home), jdir / f"{label}.transcript.jsonl",
                                             cfg["judge"]["timeout_min"])
            verdict = (result or {}).get("structured_output")
            if verdict is None and result and result.get("result"):
                match = re.search(r"\{.*\}", result["result"], re.S)
                verdict = json.loads(match.group(0)) if match else None
            if verdict is None:
                log(f"judge {pr}/{label}: no structured output ({status})")
                continue
            verdict["_judge"] = {"status": status, **result_metrics(result, wall)}
            write_json(result_path, verdict)
            shutil.rmtree(work, ignore_errors=True)  # a full tree per candidate; the verdict is all that is kept


# ---------------------------------------------------------------- report


def score(verdict, weights=(3, 1)):
    must = sum(1 for f in verdict["findings"] if f["severity"] == "must-fix")
    minor = sum(1 for f in verdict["findings"] if f["severity"] == "minor")
    unmet = any(a["status"] != "met" for a in verdict["acceptance"])
    if unmet:
        rank = "B"
    elif must == 0 and minor <= 2:
        rank = "S"
    elif must == 0:
        rank = "A+"
    elif must == 1:
        rank = "A"
    else:
        rank = "B"
    met = sum(1 for a in verdict["acceptance"] if a["status"] == "met")
    return {"must_fix": must, "minor": minor, "points": must * weights[0] + minor * weights[1], "rank": rank,
            "acceptance_met": met, "acceptance_total": len(verdict["acceptance"])}


def gather(cfg, paths):
    rows = []
    tasks = {t["pr"]: (t, p) for t, p in load_tasks(paths)}
    for pr in tasks:
        labels = read_json(paths.judge / str(pr) / "labels.json", {})
        for mpath in sorted((paths.runs / str(pr)).glob("*/*/metrics.json")):
            m = read_json(mpath)
            checks = read_json(mpath.parent / "checks.json", {})
            label = labels.get(f"{m['variant']}/{m['n']}")
            verdict = read_json(paths.judge / str(pr) / f"{label}.json") if label else None
            rows.append({"pr": pr, "m": m, "checks": checks, "label": label, "verdict": verdict,
                         "score": score(verdict) if verdict else None, "dir": mpath.parent})
    return tasks, rows


def mean(xs):
    xs = [x for x in xs if isinstance(x, (int, float))]
    return sum(xs) / len(xs) if xs else None


def fmt(x, nd=1):
    return "-" if x is None else (f"{x:.{nd}f}" if isinstance(x, float) else str(x))


def cmd_report(cfg, paths, args):
    tasks, rows = gather(cfg, paths)
    variants = [v["name"] for v in cfg["variants"]] + ["_reference"]
    lines = [f"# skillset-eval report\n", f"- repo: {cfg['repo']}", f"- tasks: {len(tasks)}", f"- generated: {dt.datetime.now():%Y-%m-%d %H:%M}", ""]
    rec = read_json(paths.out / "variants.json", {})
    lines += ["## Variants", "", "| variant | source | commit |", "|---|---|---|"]
    for v in cfg["variants"]:
        info = rec.get(v["name"], {})
        lines.append(f"| {v['name']} | {info.get('source', '-')} | {info.get('commit', '-')[:12]} |")
    lines += ["", "## Summary by variant", "",
              "Rank and points come from the judge's findings (points = must-fix x3 + minor x1, lower is better). "
              "Build/test results are shown separately and do not affect the rank. Runs with an answer leak are excluded from quality columns.", "",
              "| variant | runs | leaked | status ok | build ok | test ok | judged | rank S/A+/A/B | points (mean) | must-fix | minor | acceptance met | known issues avoided | lines changed | min | cost $ | points per $ | skills invoked | skill files read |",
              "|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|"]
    for v in variants:
        rs = [r for r in rows if r["m"]["variant"] == v]
        if not rs:
            continue
        clean = [r for r in rs if not r["m"].get("leak")]
        judged = [r for r in clean if r["score"]]
        ranks = {k: sum(1 for r in judged if r["score"]["rank"] == k) for k in ["S", "A+", "A", "B"]}
        ki = [k for r in judged for k in r["verdict"]["known_issues"]]
        acc_met = sum(r["score"]["acceptance_met"] for r in judged)
        acc_tot = sum(r["score"]["acceptance_total"] for r in judged)
        cost = mean([r["m"].get("cost_usd") for r in clean])
        pts = mean([r["score"]["points"] for r in judged])
        skills, reads = {}, {}
        for r in rs:
            if r["m"].get("entry_command"):
                skills[r["m"]["entry_command"]] = skills.get(r["m"]["entry_command"], 0) + 1
            for s, c in (r["m"].get("skills") or {}).items():
                skills[s] = skills.get(s, 0) + c
            for s, c in (r["m"].get("skill_reads") or {}).items():
                reads[s] = reads.get(s, 0) + c
        lines.append("| " + " | ".join([
            v, str(len(rs)), str(sum(1 for r in rs if r["m"].get("leak"))),
            str(sum(1 for r in rs if r["m"]["status"] == "ok")),
            str(sum(1 for r in rs if (r["checks"].get("build") or {}).get("ok"))),
            str(sum(1 for r in rs if (r["checks"].get("test") or {}).get("ok"))),
            str(len(judged)), "/".join(str(ranks[k]) for k in ranks), fmt(pts),
            fmt(mean([r["score"]["must_fix"] for r in judged])), fmt(mean([r["score"]["minor"] for r in judged])),
            f"{acc_met}/{acc_tot}" if acc_tot else "-",
            f"{sum(1 for k in ki if k['status'] == 'avoided')}/{len(ki)}" if ki else "-",
            fmt(mean([(r["m"].get("diff_raw") or {}).get("added", 0) + (r["m"].get("diff_raw") or {}).get("removed", 0) for r in clean])),
            fmt(mean([(r["m"].get("wall_sec") or 0) / 60 for r in clean if r["m"].get("wall_sec")])),
            fmt(cost, 2), fmt((pts / cost) if (pts is not None and cost) else None, 2),
            ", ".join(f"{s}x{c}" for s, c in sorted(skills.items(), key=lambda x: -x[1])[:5]) or "-",
            f"{len(reads)} skills / {sum(reads.values())} reads" if reads else "-",
        ]) + " |")
    _, viewpoint_ids = load_viewpoints(cfg)
    lines += ["", "## Findings by viewpoint (judged runs, total count)", "", "| viewpoint | " + " | ".join(variants) + " |", "|---|" + "---|" * len(variants)]
    for vp in viewpoint_ids:
        cells = []
        for v in variants:
            fs = [f for r in rows if r["m"]["variant"] == v and r["verdict"] and not r["m"].get("leak") for f in r["verdict"]["findings"] if f["viewpoint"] == vp]
            cells.append(f"{sum(1 for f in fs if f['severity'] == 'must-fix')}/{sum(1 for f in fs if f['severity'] == 'minor')}" if fs else "-")
        lines.append(f"| {vp} | " + " | ".join(cells) + " |")
    lines += ["", "(cells: must-fix/minor)", "", "## Per task", ""]
    for pr, (t, p) in tasks.items():
        lines += [f"### PR {pr} ({t['kind']}{', UI' if t.get('ui') else ''})", "", f"[compare page](compare/{pr}.html)", "",
                  "| candidate | label | status | leak | build | test | rank | points | must-fix | minor | acceptance | known issues | visual | cost $ | min |",
                  "|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|"]
        for r in sorted((r for r in rows if r["pr"] == pr), key=lambda r: (r["m"]["variant"], r["m"]["n"])):
            s, vd, ch = r["score"] or {}, r["verdict"] or {}, r["checks"]
            ki = vd.get("known_issues") or []
            lines.append("| " + " | ".join([
                f"{r['m']['variant']}/{r['m']['n']}", r["label"] or "-", r["m"]["status"], "yes" if r["m"].get("leak") else "",
                "ok" if (ch.get("build") or {}).get("ok") else ("-" if not ch.get("build") else "fail"),
                "ok" if (ch.get("test") or {}).get("ok") else ("-" if not ch.get("test") else "fail"),
                s.get("rank", "-"), fmt(s.get("points")), fmt(s.get("must_fix")), fmt(s.get("minor")),
                f"{s['acceptance_met']}/{s['acceptance_total']}" if s else "-",
                ", ".join(k["status"] for k in ki) or "-", (vd.get("visual") or {}).get("status", "-"),
                fmt(r["m"].get("cost_usd"), 2), fmt((r["m"].get("wall_sec") or 0) / 60 if r["m"].get("wall_sec") else None),
            ]) + " |")
        lines.append("")
    (paths.out / "report.md").write_text("\n".join(lines) + "\n")
    write_compare_pages(cfg, paths, tasks, rows)
    log(f"wrote {paths.out / 'report.md'}")


def write_compare_pages(cfg, paths, tasks, rows):
    cdir = paths.out / "compare"
    cdir.mkdir(parents=True, exist_ok=True)
    css = ("body{font-family:-apple-system,sans-serif;margin:16px}table{border-collapse:collapse}td,th{border:1px solid #ccc;padding:6px;vertical-align:top}"
           ".grid{display:flex;gap:12px;overflow-x:auto}.col{min-width:420px;max-width:520px;border:1px solid #ddd;padding:8px}"
           "pre{white-space:pre-wrap;font-size:11px;max-height:600px;overflow:auto;background:#f7f7f7}.must{color:#b00}.minor{color:#a60}img{max-width:100%}")
    for pr, (t, p) in tasks.items():
        cols = []
        for r in sorted((r for r in rows if r["pr"] == pr), key=lambda r: (r["m"]["variant"] == "_reference", r["m"]["variant"], r["m"]["n"])):
            m, vd, s, ch = r["m"], r["verdict"] or {}, r["score"] or {}, r["checks"]
            findings = "".join(
                f"<li class='{'must' if f['severity'] == 'must-fix' else 'minor'}'>[{html.escape(f['severity'])}] {html.escape(f['viewpoint'])} "
                f"<code>{html.escape(f['location'])}</code> {html.escape(f['summary'])}</li>" for f in vd.get("findings", []))
            acc = "".join(f"<li>{html.escape(a['status'])}: {html.escape(a['criterion'])}</li>" for a in vd.get("acceptance", []))
            imgs = "".join(f"<img src='{os.path.relpath(img, cdir)}' title='{html.escape(img.name)}'>"
                           for img in sorted((r["dir"] / "evidence").glob("*")) if img.suffix.lower() in (".png", ".jpg", ".jpeg"))
            patch = r["dir"] / "diff.raw.patch"
            diff = patch.read_text() if patch.exists() else ""
            cols.append(
                f"<div class='col'><h3>{html.escape(m['variant'])}/{m['n']} <small>({html.escape(r['label'] or '-')})</small></h3>"
                f"<p>status {html.escape(m['status'])}{' / LEAK' if m.get('leak') else ''} / build {('ok' if (ch.get('build') or {}).get('ok') else 'fail') if ch.get('build') else '-'}"
                f" / test {('ok' if (ch.get('test') or {}).get('ok') else 'fail') if ch.get('test') else '-'}<br>"
                f"rank <b>{s.get('rank', '-')}</b> points {s.get('points', '-')} / cost ${fmt(m.get('cost_usd'), 2)} / {fmt((m.get('wall_sec') or 0) / 60)} min<br>"
                f"skills {html.escape(json.dumps(m.get('skills') or {}, ensure_ascii=False))}</p>"
                f"<p>{html.escape(vd.get('summary', ''))}</p><h4>Acceptance</h4><ul>{acc}</ul><h4>Findings</h4><ul>{findings}</ul>"
                f"<h4>Screenshots</h4>{imgs or '-'}<details><summary>diff ({len(diff.splitlines())} lines)</summary><pre>{html.escape(diff)}</pre></details></div>")
        body = (f"<h1>PR {pr}</h1><h2>Task</h2><pre>{html.escape(t['prompt'])}</pre>"
                f"<h2>Acceptance</h2><ul>{''.join(f'<li>{html.escape(a)}</li>' for a in t['acceptance'])}</ul>"
                f"<h2>Candidates</h2><div class='grid'>{''.join(cols)}</div>")
        (cdir / f"{pr}.html").write_text(f"<!doctype html><meta charset='utf-8'><title>PR {pr}</title><style>{css}</style>{body}")


# ---------------------------------------------------------------- status


def cmd_status(cfg, paths, args):
    tasks = load_tasks(paths)
    print(f"out: {paths.out}\nwork: {paths.work}\ntasks (verdict=use): {len(tasks)}")
    for v in cfg["variants"]:
        print(f"home {v['name']}: {'ready' if (variant_home(paths, v) / '.skillset-eval-ready').exists() else 'missing'}")
    for t, _ in tasks:
        cells = []
        for v in cfg["variants"]:
            done = sum((paths.run_out(t["pr"], v["name"], n) / "metrics.json").exists() for n in range(1, cfg["runs_per_variant"] + 1))
            cells.append(f"{v['name']}={done}/{cfg['runs_per_variant']}")
        ref = "ref=" + ("done" if (paths.ref_out(t["pr"]) / "metrics.json").exists() else "-")
        judged = len(list((paths.judge / str(t["pr"])).glob("C*.json"))) if (paths.judge / str(t["pr"])).exists() else 0
        print(f"  {t['pr']}: " + " ".join(cells) + f" {ref} judged={judged}")


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("command", choices=["collect", "tasks", "homes", "doctor", "run", "analyze", "reference", "measure", "judge", "report", "status"])
    ap.add_argument("--config", required=True)
    ap.add_argument("--out", required=True)
    ap.add_argument("--task", type=int, action="append", help="limit to these PR numbers")
    ap.add_argument("--variant", action="append", help="limit to these variants")
    ap.add_argument("--limit", type=int, help="run at most this many pending runs")
    ap.add_argument("--force", action="store_true")
    args = ap.parse_args()
    cfg = load_config(args.config)
    paths = Paths(cfg, args.out)
    paths.out.mkdir(parents=True, exist_ok=True)
    paths.work.mkdir(parents=True, exist_ok=True)
    globals()[f"cmd_{args.command}"](cfg, paths, args)


if __name__ == "__main__":
    main()
