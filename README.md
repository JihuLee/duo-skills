# idea-duo

[Korean](README.ko.md)

A Claude Code skill that **brainstorms with Claude and a Codex (GPT) model at the same time, without letting either see the other's ideas**, then compares and merges the two lists. You choose the Codex model.

1. **Diverge.** Both models get the same brief and write their ideas separately.
2. **Converge.** Claude sorts them: ideas only one model had, ideas both had, useful combinations, and a top 3.
3. **Attack** (optional). Both models criticize the ideas you pick, and you see only where they disagree.

Why blind? In [a study of LLM-written research proposals](https://arxiv.org/abs/2604.18005), setups that kept the writers independent gave more diverse ideas, with only modest differences in judged quality. That study did not test this skill, and this skill has no benchmark of its own.

## Requirements

- Claude Code
- [Codex CLI](https://github.com/openai/codex), logged in (`codex login`). Tested with 0.180.0; older versions may lack options it uses.
- Python 3.8 or later, no extra packages

## Install

```bash
npx skills add JihuLee/idea-duo -g
```

## Use

```
/idea-duo ways to detect label noise in small medical datasets, one GPU, two weeks
```

Or just ask: "brainstorm this with Codex too". Results are saved in `idea-duo/<date>-<topic>/` in your working directory.

## Choose the Codex model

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
- The setting is saved in `~/.config/idea-duo/config.json` and does not change Codex's own config.

## Good to know

- Your brief is sent to OpenAI through your own Codex login, and both Claude and Codex usage are consumed.
- Codex runs read-only in an empty temporary folder with web search on. Read-only stops it from changing files; it does not strictly stop it from reading them.
- Neither model's claims about novelty are checked. For research ideas, follow up with a prior-work check such as [novelty-gate](https://github.com/JihuLee/research-topic-skills).

## License

MIT
