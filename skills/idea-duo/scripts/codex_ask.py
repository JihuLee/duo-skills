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
