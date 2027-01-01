#!/usr/bin/env python3
"""Run a Codex model on a prompt file, with a user-configurable model and effort.

The same file ships in every skill of this repository, so each skill installs on its own.
Settings are kept per skill, named after the skill's folder.
"""
import argparse
import json
import os
import re
import subprocess
import sys
import tempfile
import threading
import time
from pathlib import Path

CODEX_HOME = Path(os.environ.get("CODEX_HOME") or Path.home() / ".codex")
SKILL = Path(__file__).resolve().parents[1].name
CONFIG = Path(os.environ.get("XDG_CONFIG_HOME") or Path.home() / ".config") / SKILL / "config.json"
NO_LIST = "Codex has no model list yet. Run `codex login`, start `codex` once, then retry."
DEFAULTS = {"model": "astra-latest", "effort": "inherit"}


def die(msg):
    sys.exit(f"{SKILL}: {msg}")


def load_config():
    if not CONFIG.exists():
        return dict(DEFAULTS)
    try:
        return {**DEFAULTS, **json.loads(CONFIG.read_text())}
    except ValueError as e:
        die(f"{CONFIG} is not valid JSON ({e}). Fix it or run: config --reset")


def load_models():
    """Models Codex last listed for this account: {slug: [efforts]}. Empty if unknown."""
    try:
        data = json.loads((CODEX_HOME / "models_cache.json").read_text())
        return {m["slug"]: [x["effort"] for x in m.get("supported_reasoning_levels", [])]
                for m in data["models"]}
    except (OSError, ValueError, KeyError, TypeError):
        return {}


def codex_default(key):
    """A top-level string from Codex's config.toml, for display and checks only."""
    try:
        text = (CODEX_HOME / "config.toml").read_text()
    except OSError:
        return None
    top = re.split(r"^\s*\[", text, maxsplit=1, flags=re.M)[0]
    m = re.search(rf'^\s*{key}\s*=\s*["\']([^"\']+)["\']', top, re.M)
    return m.group(1) if m else None


def resolve(model, effort):
    """Return (model, effort) to pass to Codex; None means let Codex decide."""
    models = load_models()
    if model == "inherit":
        slug = None
    elif model.endswith("-latest"):
        if not models:
            die(NO_LIST)
        family = model[: -len("-latest")]
        found = [(tuple(map(int, m.group(1).split("."))), s) for s in models
                 if (m := re.fullmatch(rf"gpt-(\d+(?:\.\d+)*)-{re.escape(family)}", s))]
        if not found:
            die(f"no '{family}' model in Codex's list. Available: {', '.join(models)}")
        slug = max(found)[1]
    else:
        slug = model
        if models and slug not in models:
            die(f"'{slug}' is not in Codex's list. Available: {', '.join(models)}")
    level = None if effort == "inherit" else effort
    shown_model = slug or codex_default("model")
    shown_level = level or codex_default("model_reasoning_effort")
    allowed = models.get(shown_model)
    if allowed and shown_level and shown_level not in allowed:
        die(f"{shown_model} does not support effort '{shown_level}'. Use one of: {', '.join(allowed)}")
    return slug, level, shown_model or "Codex default", shown_level or "Codex default"


def read_limits():
    """Codex usage limits, read from its app server without a model call. None if unavailable."""
    try:
        p = subprocess.Popen(["codex", "app-server"], stdin=subprocess.PIPE, stdout=subprocess.PIPE,
                             stderr=subprocess.DEVNULL, text=True)
    except OSError:
        return None
    timer = threading.Timer(15, p.kill)
    timer.start()

    def send(msg):
        p.stdin.write(json.dumps(msg) + "\n")
        p.stdin.flush()

    try:
        send({"id": 1, "method": "initialize", "params": {"clientInfo": {"name": SKILL, "version": "1"}}})
        for line in p.stdout:
            msg = json.loads(line)
            if msg.get("id") == 1:
                send({"method": "initialized"})
                send({"id": 2, "method": "account/rateLimits/read"})
            elif msg.get("id") == 2:
                result = msg.get("result")
                return result if isinstance(result, dict) and result.get("rateLimits") else None
    except (OSError, ValueError, AttributeError):
        pass
    finally:
        timer.cancel()
        p.kill()
        p.wait()
    return None


def windows(limits):
    """[(name, used percent, reset text)] for every window Codex reports."""
    rows = []
    groups = limits.get("rateLimitsByLimitId") or {"codex": limits["rateLimits"]}
    for key, group in groups.items():
        for part in ("primary", "secondary"):
            w = (group or {}).get(part)
            if not w or w.get("usedPercent") is None:
                continue
            mins = w.get("windowDurationMins") or 0
            span = f"{mins // 1440}-day" if mins >= 1440 else f"{mins // 60}-hour" if mins >= 60 else part
            name = span if key == "codex" else f"{group.get('limitName') or key} {span}"
            at, reset = w.get("resetsAt"), "unknown"
            if at:
                left = max(0, int(at - time.time())) // 60
                wait = f"{left // 1440}d {left % 1440 // 60}h" if left >= 1440 else f"{left // 60}h {left % 60}m"
                reset = f"{time.strftime('%Y-%m-%d %H:%M UTC%z', time.localtime(at))} (in {wait})"
            rows.append((name, w["usedPercent"], reset))
    return rows


def used_up(limits):
    credits = limits["rateLimits"].get("credits") or {}
    return limits.get("ordinaryUsageAllowed") is False and not (credits.get("hasCredits") or credits.get("unlimited"))


def show(rows):
    return "\n".join(f"{name:8} {used:>3}% used, resets {reset}" for name, used, reset in rows)


def cmd_limits(_):
    limits = read_limits()
    if not limits:
        die("could not read the Codex limits (not logged in with ChatGPT, or this Codex version does not report them)")
    print(show(windows(limits)))
    print("status:  " + ("USED UP, calls will fail until a reset" if used_up(limits) else "available"))


def cmd_config(a):
    if a.reset:
        CONFIG.unlink(missing_ok=True)
    cfg = load_config()
    if a.model or a.effort:
        cfg.update({k: v for k, v in (("model", a.model), ("effort", a.effort)) if v})
        resolve(cfg["model"], cfg["effort"])  # refuse before saving
        CONFIG.parent.mkdir(parents=True, exist_ok=True)
        CONFIG.write_text(json.dumps(cfg, indent=2) + "\n")
    _, _, m, e = resolve(cfg["model"], cfg["effort"])
    print(f"model:  {cfg['model']} -> {m}\neffort: {cfg['effort']} -> {e}\nfile:   {CONFIG}"
          + ("" if CONFIG.exists() else " (not created; using defaults)"))


def cmd_models(_):
    models = load_models()
    if not models:
        die(NO_LIST)
    for slug, efforts in models.items():
        print(f"{slug:20} {', '.join(efforts)}")


def cmd_ask(a):
    cfg = load_config()
    slug, level, m, e = resolve(a.model or cfg["model"], a.effort or cfg["effort"])
    try:
        prompt = Path(a.prompt_file).read_text()
    except OSError as err:
        die(f"cannot read the prompt: {err}")
    out = Path(a.out).resolve()
    limits = read_limits()
    if limits and used_up(limits):
        print(f"{SKILL}: Codex usage limit reached; nothing was sent.\n{show(windows(limits))}", file=sys.stderr)
        sys.exit(3)
    for name, used, reset in windows(limits) if limits else []:
        if used >= 80:
            print(f"warning: {name} Codex limit {used}% used, resets {reset}")
    out.parent.mkdir(parents=True, exist_ok=True)
    print(f"Codex model: {m}, effort: {e}", flush=True)
    with tempfile.TemporaryDirectory(prefix=f"{SKILL}-") as tmp:
        last = Path(tmp) / "last.md"
        work = Path(tmp) / "work"  # empty, so Codex starts from the prompt alone
        work.mkdir()
        cmd = ["codex", "exec", "--sandbox", "read-only", "--skip-git-repo-check", "--ephemeral",
               "--no-read-memories", "--web-search", a.web_search, "-C", str(work), "-o", str(last)]
        if slug:
            cmd += ["--model", slug]
        if level:
            cmd += ["--effort", level]
        try:
            r = subprocess.run(cmd + ["-"], input=prompt, text=True, capture_output=True)
        except FileNotFoundError:
            die("the codex command was not found")
        answer = last.read_text() if last.exists() else ""
        if r.returncode or not answer.strip():
            die(f"Codex failed (exit {r.returncode}).\n{(r.stderr or r.stdout)[-2000:]}")
    out.write_text(f"<!-- Codex model: {m}, effort: {e} -->\n\n{answer.rstrip()}\n")
    print(f"saved: {out}")


def main():
    p = argparse.ArgumentParser(description=__doc__)
    sub = p.add_subparsers(dest="cmd", required=True)
    c = sub.add_parser("config", help="show or change the saved model and effort")
    c.add_argument("--model")
    c.add_argument("--effort")
    c.add_argument("--reset", action="store_true")
    c.set_defaults(fn=cmd_config)
    sub.add_parser("models", help="list available models and efforts").set_defaults(fn=cmd_models)
    sub.add_parser("limits", help="show how much Codex usage is left").set_defaults(fn=cmd_limits)
    k = sub.add_parser("ask", help="run Codex on a prompt file")
    k.add_argument("--prompt-file", required=True)
    k.add_argument("--out", required=True)
    k.add_argument("--model", help="for this run only")
    k.add_argument("--effort", help="for this run only")
    k.add_argument("--web-search", default="live", choices=["disabled", "cached", "indexed", "live"])
    k.set_defaults(fn=cmd_ask)
    a = p.parse_args()
    a.fn(a)


if __name__ == "__main__":
    main()
