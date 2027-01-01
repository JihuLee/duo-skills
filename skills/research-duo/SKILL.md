---
name: research-duo
description: Claude leads and hands self-contained hard pieces of research work to a Codex (GPT) model such as Astra, then checks what comes back, and re-plans when it fails. Covers proving or refuting a lemma or theorem, derivations, counterexample search, critique of a method or argument, and a fresh diagnosis after Claude has failed twice. Also shows or changes the Codex model and effort it uses. Use when someone asks to have Codex or Astra prove, derive, refute or critique something, wants Claude to orchestrate another model, or is stuck on such a piece (then propose it and wait), in any language (e.g. "이 보조정리 astra한테 증명시켜줘", "astra로 반례 찾아줘", "research-duo 모델 바꿔줘"). Not for brainstorming ideas (use idea-duo), prior-work checks (use novelty-gate) or writing code.
compatibility: Claude Code, with the Codex CLI installed and logged in. Python 3.8+ stdlib only.
argument-hint: "[--model M] [--effort E] <what to prove, derive, refute or critique>  |  config [--model M] [--effort E]  |  models  |  limits"
---

# Research duo

You are the planner and the judge. Codex is a specialist you call for one bounded piece at a time. It sees only the text you send, and it cannot see this conversation.

Runner: `python3 <this-skill-dir>/scripts/codex_ask.py` (called `RUN` below). Talk to the user in their language.

## Model settings

| The user wants | Do |
|---|---|
| see the settings | `RUN config` |
| change the default from now on | `RUN config --model M --effort E` (either one alone is fine) |
| see what is available | `RUN models` |
| another model just this time | add `--model M` / `--effort E` to each `RUN ask` of this task |
| back to the defaults | `RUN config --reset` |
| see how much Codex usage is left | `RUN limits` (no model call) |

`M` is an exact model id, `<family>-latest` (such as `astra-latest`), or `inherit` (Codex's own config). Never substitute another model when one is refused; show the error and let the user choose. If the request is only about settings or limits, stop after that. `limits` prints times in this machine's zone; give them in the user's.

## 1. Route

| Piece of work | Who |
|---|---|
| Prove or refute a precise claim | Codex, following [references/proof.md](references/proof.md) |
| Derivation, counterexample search, critique, second diagnosis | Codex, as a consult (section 4) |
| New ideas | `idea-duo`, if installed |
| Code changes, debugging in the repository | You, or the official Codex plugin if the user wants it |
| Framing the problem, choosing assumptions, literature claims, final judgment | You and the user |

Delegate only when the piece is self-contained, matters, and can be checked. If explaining it would take longer than doing it, do it yourself. Do not send an open conjecture and expect a proof; ask for a special case, a counterexample or a partial result.

## 2. Permission
Every call sends text to OpenAI and uses the user's Codex quota.
- **The user asked for it** ("have Astra prove this"): that covers this task, including its repairs.
- **You think it would help:** propose it in one line (the piece, what would be sent, the model, the most calls it can take) and wait.
- **Standing permission:** if the project's CLAUDE.md or the user allows delegation without asking, stay inside the limits it states, and say in one line when you do it.

If what you would send contains something the user may not want to share, such as unpublished results or data, and they have not already agreed to send it, ask first. Send the least that makes the piece solvable.

**Check what is left** with `RUN limits` before the first call of a task. Used up: do not call; say when it resets, and offer to do the parts that are yours now (statement, counterexample search, plan). At 80% or more and the task may take several calls: say so and ask before starting. If it cannot be read, go on.

## 3. Hand-off
Make a run folder `research-duo/<YYYY-MM-DD>-<slug>/` in the working directory. Each prompt file contains:
1. **Task**, one sentence, and what counts as done.
2. **Setting:** every definition and assumption needed. Codex starts from an empty folder.
3. **Settled:** what may be used without proof. **Fixed:** what must not change.
4. **Return format**, including "say where you are stuck" and "list routes that failed and why".
5. "Work from this text and the web only; do not look through local files. Mark anything about prior work that you did not check as unverified."

Do not reveal the answer you hope for. Run it with Bash `run_in_background: true`:

`RUN ask --prompt-file <run>/<name>.md --out <run>/<name>.out.md [--model M] [--effort E] [--web-search disabled]`

Its first output line names the model and effort; tell the user. Wait for the completion notice, do not poll. Calls do not remember earlier ones, so a follow-up resends the task, the current version and the exact objection.

## 4. Consult
For one bounded question: send it, then check the answer yourself before using it. Recompute what can be recomputed, test a claimed counterexample on the exact statement, and open any source it cites. Report what held up, what did not, and what you could not check. If you and Codex disagree, show both positions and what would settle it. Do not average them.

## 5. When control returns to you
Stop delegating and re-plan when:
- the same objection comes back after a repair;
- the task, claim or assumptions would have to change (then ask the user);
- the approach itself is wrong, not one step;
- the call limit is reached.

Re-plan once. If that fails too, stop and report the best partial result and the exact point where it breaks. That is a useful outcome; do not dress it up. A failed or unreadable call is "no answer", not a wrong answer; retry it once.

## 6. Continue later
The run folder is the memory, so a new Claude session can go on from it. Keep `status.md` there up to date after every step: the task, what the user approved (including what may be sent and the call limit), calls used, results, what comes next.
- When the user wants to go on, list `research-duo/*/`, pick the matching run (ask only if several fit), and read `status.md` and the latest files first.
- A prompt file without its `.out.md` means that call never finished, for example because the Codex quota ran out. Run the same call again; it does not count as a failed attempt.
- Give every new call new file names; never overwrite an answer. Calls already used still count toward the limit.

## 7. Report
Give the outcome, what was checked and by whom, what is still open, the number of Codex calls, and the files. Two models agreeing is evidence, not proof. Never call something verified because both accepted it.
