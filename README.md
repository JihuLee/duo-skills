# duo-skills

[Korean](README.ko.md)

Two Claude Code skills for working with **Claude and a Codex (GPT) model together**. You choose the Codex model; the default is the newest Astra.

| Skill | You say | What happens |
|---|---|---|
| `idea-duo` | "Brainstorm this with Codex too" | Both models write ideas without seeing the other's. Claude compares and merges them, and both can then attack the ones you pick. |
| `research-duo` | "Have Astra prove this lemma" | Claude leads: it fixes the task, hands the hard piece to Codex, has the result checked by a fresh reader, and re-plans or stops when it fails. |

Use `idea-duo` to widen the options and `research-duo` to work on one hard, checkable piece: a proof, a derivation, a counterexample, a critique.

## Requirements

- Claude Code
- [Codex CLI](https://github.com/openai/codex), logged in (`codex login`). Tested with 0.180.0; older versions may lack options the skills use.
- Python 3.8 or later, no extra packages

The Codex plugin for Claude Code is not needed: both skills run the Codex CLI directly.

## Install

```bash
npx skills add JihuLee/duo-skills -g
```

To install only one, add `--skill idea-duo` or `--skill research-duo`.

## idea-duo

```
/idea-duo ways to get a lab to keep experiment logs, no new tools, under 10 minutes a week
```

Any topic works. State your limits (time, money, tools, what you already tried): Codex sees only what is sent, so they keep the ideas realistic.

1. **Diverge.** Both models get the same brief and write separately.
2. **Converge.** Claude sorts the ideas: only one model had it, both had it, useful combinations, and a top 3.
3. **Attack** (optional). Both criticize the ideas you pick, and you see where they disagree.

Why blind? In [a study of LLM-written research proposals](https://arxiv.org/abs/2604.18005), setups that kept the writers independent gave more diverse ideas, with only modest differences in judged quality. That study did not test this skill.

## research-duo

```
/research-duo prove: for every stopping time tau >= m, P(|S_tau/tau| >= t) <= 2 exp(-m t^2/2)
```

For a proof:
1. Claude writes the exact statement and you confirm it.
2. It looks for a counterexample first.
3. Codex proves or refutes it, hardest step first, and marks its gaps.
4. A fresh Claude reader, who sees only the claim and the proof, checks every step.
5. A rejected step goes back for repair. If that fails, Claude changes the approach once, then stops and tells you where it breaks.

**A passed check is not a verified proof.** Every result says "Human check: not done" until you change it.

By default Claude proposes a hand-off and waits for your yes. To let it delegate on its own in one project, add something like this to that project's `CLAUDE.md`:

```
Use the research-duo skill without asking for self-contained proofs, derivations and counterexample searches,
at most 5 Codex calls per task. Ask first if the text would include unpublished results or data.
```

This is guidance, so Claude may still miss a chance to delegate. Asking by name always works.

It is not a copy of an in-app orchestrator mode: Claude Code cannot switch to a GPT model inside its own conversation, so each hand-off is a separate call that carries only the text Claude sends.

## Continue later

Just say "go on with yesterday's experiment log ideas", in the same Claude session or a new one. Everything needed is in the run folder (`idea-duo/<date>-<topic>/` or `research-duo/<date>-<topic>/`), so start Claude Code in the same working directory. If your Codex quota ran out midway, the unfinished call is run again and the finished parts are kept.

Codex itself remembers nothing between calls and no Codex session is saved on your computer. Claude sends what is needed again each time.

## Choose the Codex model

Each skill keeps its own setting. Replace `idea-duo` with `research-duo` as needed.

| You want | Type |
|---|---|
| See the current setting | `/idea-duo config` |
| Change the default | `/idea-duo config --model sol-latest --effort high` |
| Use another model once | `/idea-duo --model gpt-6.2-astra <topic>` |
| List available models | `/idea-duo models` |
| Go back to the defaults | `/idea-duo config --reset` |

- `--model` takes an exact model id, `<family>-latest` (the newest version of that family your Codex lists), or `inherit` (the model in your Codex config).
- The defaults are `astra-latest` and the effort in your Codex config. If your account does not list an Astra model, set another one first.
- A model or effort that Codex does not list is refused, never silently replaced.
- Settings are saved in `~/.config/<skill>/config.json` and do not change Codex's own config.

## Check your Codex limit

`/idea-duo limits` (or `/research-duo limits`) shows how much of each Codex usage window is used and when it resets. It makes no model call, so it costs nothing. Both skills also check before calling Codex: if the limit is used up, nothing is sent and you are told when it resets.

This uses Codex's experimental app server and a ChatGPT login. If the limits cannot be read, the skills go on without the check.

## Good to know

- What you send goes to OpenAI through your own Codex login, and both Claude and Codex usage are consumed. Leave out what you want to keep private.
- Codex runs read-only in an empty temporary folder, with web search on unless a call turns it off. Read-only stops it from changing files; it does not strictly stop it from reading them.
- There is no benchmark showing that two models beat one here. In one small trial of `research-duo`'s steps (two textbook-style claims, one true and one false), Codex and Claude alone did equally well.
- For research ideas, follow up with a prior-work check such as [novelty-gate](https://github.com/JihuLee/research-topic-skills).

## Development

`scripts/codex_ask.py` is the same file in both skills, so that each installs on its own. Change both together; this should print nothing:

```bash
diff skills/idea-duo/scripts/codex_ask.py skills/research-duo/scripts/codex_ask.py
```

## License

MIT
