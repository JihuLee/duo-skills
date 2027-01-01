---
name: idea-duo
description: Brainstorms with two model families at once. Claude and a Codex (GPT) model each generate ideas without seeing the other's, then Claude compares, merges and, on request, has both attack the finalists. Also shows or changes which Codex model and effort it uses. Use when someone wants fresh ideas from Codex or Astra together with Claude, asks for idea-duo, or wants to change the idea-duo model, in any language (e.g. "astra랑 같이 아이디어 내줘", "아이디어 발산해줘", "idea-duo 모델 바꿔줘"). Not for vetting one existing idea against prior work (use novelty-gate) or for handing coding or debugging to Codex.
compatibility: Claude Code, with the Codex CLI installed and logged in. Python 3.8+ stdlib only.
argument-hint: "[--model M] [--effort E] [--n 8] <topic>  |  config [--model M] [--effort E]  |  models  |  limits"
---

# Idea duo

Two models that do not see each other's ideas cover more ground than one, or than two in conversation. Keep that independence until both lists exist.

Runner: `python3 <this-skill-dir>/scripts/codex_ask.py` (called `RUN` below). Talk to the user in their language.

## Model settings
Map the request to one of these:

| The user wants | Do |
|---|---|
| see the settings | `RUN config` |
| change the default from now on | `RUN config --model M --effort E` (either one alone is fine) |
| see what is available | `RUN models` |
| another model just this time | add `--model M` / `--effort E` to `RUN ask` |
| back to the defaults | `RUN config --reset` |
| see how much Codex usage is left | `RUN limits` (no model call) |

- `M` is an exact model id, `<family>-latest` (such as `astra-latest`, `sol-latest`: the newest version of that family Codex lists), or `inherit` (whatever `~/.codex/config.toml` says). `E` is a level the model supports, or `inherit`.
- Change the saved default only when the user means it to last. "이번엔 sol로" is a one-off.
- Never substitute another model when one is refused. Show the error and the list, and let the user choose.
- If the request is only about settings or limits, stop after that.
- `limits` prints times in this machine's zone; give them in the user's.

## 1. Brief
Make a run folder `idea-duo/<YYYY-MM-DD>-<slug>/` in the working directory. Write `brief.md`: the problem, background, constraints (data, compute, time), what was already tried or rejected, what a good idea looks like, and the number of ideas (default 8). Inline what matters from the user's files, since Codex runs in an empty folder. Ask the user something only if the topic itself is unclear.

The brief must not contain your own ideas, leanings or the run folder's path. End it with:

> Give N ideas that differ in mechanism, not in wording. Include at least two you think most people would dismiss. For each: a title, the core idea in 2-3 sentences, why it might work, the assumption most likely to be false, and the cheapest test that could kill it. Work only from this brief and the web; do not look through local files. Mark any claim about prior work that you did not check as unverified.

## 2. Diverge, blind
First run `RUN limits`. Used up: say when it resets, and offer to write your own list now and add Codex's later. At 80% or more: say so and go on. If it cannot be read, go on.

1. Start Codex with Bash `run_in_background: true`:
   `RUN ask --prompt-file <run>/brief.md --out <run>/codex.md [--model M] [--effort E]`
   The first line it prints names the model and effort. Tell the user which one is running.
2. Meanwhile write your own N ideas from the same brief to `<run>/claude.md`, same format. Do not open `codex.md` before this file is saved, even if Codex finishes first, and do not revise `claude.md` afterwards.
3. Wait for the completion notice; do not poll. High effort can take many minutes. If Codex fails, show its error and offer your list as a one-model result. Never fill in ideas on its behalf.

## 3. Converge
Write `<run>/ideas.md` and show the user a short version:
- **Only one model had it** first, marked Codex or Claude. These are what the second model added.
- **Both had it**: may be solid, may just be obvious. Say which you think.
- **Combinations**: only where one idea fixes the other's weakest assumption.
- **Your top 3**, with a reason each. Judge Codex's ideas as strictly as your own, and keep its strange ones in the list even when you would not pick them.

Novelty statements from either model are unverified here. Do not write "new" or "no prior work".

## 4. Attack (only when the user picks ideas or asks)
Write `<run>/attack.md` with the chosen ideas, not saying who proposed them. Ask for the strongest objection, the closest known approach, and the cheapest experiment that would kill each. Run it with `RUN ask --prompt-file <run>/attack.md --out <run>/attack_codex.md` in the background while you write your own critique to `<run>/attack_claude.md`. Then show only where the two disagree, and what would settle it. One round is enough unless the user wants more.

## 5. Continue later
Codex remembers nothing between calls; the run folder is the memory. It is enough for a new Claude session to go on.
- When the user wants to go on with an earlier topic, list `idea-duo/*/`, pick the matching run (ask only if several fit), and read its files before doing anything.
- A prompt file without its answer file means that call never finished, for example because the Codex quota ran out. Run the same call again; do not redo the finished parts. If `claude.md` is missing, write it before opening `codex.md`.
- To develop an idea further with Codex, write a new prompt file with the brief, that idea in full and the question. Give every new call new file names; never overwrite an answer.
- After each stage, update `status.md` in the run folder: what is done, what the user decided, what comes next.

## 6. Next
For a research idea that survives, suggest `novelty-gate` if it is installed. When the user settles on an idea, append a line to `idea-duo/log.md`: date, topic, chosen idea, origin (codex / claude / combined), Codex model. It shows over time which model earns its share.
