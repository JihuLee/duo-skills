# Proof procedure

The danger is a fluent wrong proof that now looks refereed. Every step below exists to keep that visible.

Files in the run folder: `statement.md`, `attempt-1.md` (prompt) and `attempt-1.out.md` (answer), `check-1.md`, and so on, plus `status.md`.

## 1. Fix the statement
Write `statement.md`: quantifiers in order, every assumption, definitions, norms, the probability space, what each constant may depend on, and which known results may be used. Show it to the user and get a yes before the first call. Combine this with the permission question, so it is one interruption. If the user gave an exact statement and nothing had to be filled in, show it and go on.

It never changes silently. A weaker claim is a new version that the user approves.

## 2. Try to break it
Before spending a call, test trivial, boundary and low-dimensional cases, and compute numerically where you can with a small script. Check that the assumptions can all hold at once. If you find a counterexample, verify it, report it and stop.

## 3. Plan
List the lemmas and name the hardest step. Start with that one: easy lemmas around a hole are worth nothing. Send one lemma at a time unless the whole proof is short.

## 4. Attempt
The prompt is the hand-off from SKILL.md with the statement, plus:

> The claim may be true or false; nobody is telling you which. First try to break it on small and extreme cases. Then prove it or refute it. Do not change the statement, its constants or its assumptions.
> Return in this order: (1) Status: PROVED, REFUTED, PARTIAL or STUCK. (2) The statement you actually proved or refuted, word for word. (3) Numbered steps, each with its justification; "clearly" or "by a standard argument" counts as a gap; name every outside theorem and check each of its hypotheses. (4) The hardest step and why it is right. (5) Every remaining gap, marked GAP. (6) Routes tried that failed, and why.

Include your plan only as a suggestion it may reject.

## 5. Check
First compare the statement it proved with `statement.md` yourself, word for word.

Then start a fresh subagent as the referee. Give it a file with only the setting, the claim and this one proof: no plan, no author, no earlier objections, no other proofs (another answer can give the error away). Tell it:

> Check the exact claim first, then the hardest step, then every other step, including cited theorems' hypotheses and the arithmetic. A true conclusion with an invalid step is a REJECT. Do not trust the proof's own statement that it has no gaps. Return ACCEPT, REJECT (the first invalid step, quoted, why it is invalid, and a counterexample to that step if you can) or ABSTAIN (what you could not check).

Look yourself for the usual failures: a quantity chosen from the data treated as fixed, independence assumed after conditioning, a missing union bound, limit and expectation swapped, constants that hide the dimension, an assumption that is never used. Open every cited theorem at its source and match its hypotheses.

A refutation gets the same check, on the exact statement.

For a result that carries a paper, add a second referee: a separate `RUN ask` with the same referee file. ABSTAIN is not REJECT. If referees disagree, settle the quoted step; do not vote.

## 6. Repair
Send the statement, the full current proof and only the quoted objection. Ask for the complete corrected proof, or for REFUTED or STUCK if it cannot be fixed. Check every new version in full with a new referee, not just the changed line.

- One repair per approach. Allow a second only if the first objection is closed and the new one is different.
- Then control returns to you: one new approach, with one repair.
- At most 5 proving calls in total, unless the user raises it. Referee calls are extra; say how many.

## 7. Status
Besides what SKILL.md asks for, `status.md` holds the claim version, the outcome, each check with its verdict, unchecked citations, open gaps, the number of calls, and this line, which only the user may change:

`Human check: not done`

Say only what was earned:

| Situation | Say |
|---|---|
| A referee accepted it | "candidate proof; these checks found no error" |
| A step is open | "partial; gap at step k" |
| A checked counterexample exists | "refuted", with the counterexample |
| Lean compiled it without `sorry` or extra axioms, and the user confirmed the formal statement matches | "formally verified" |

Then tell the user what to read first: the hardest step, each cited theorem's hypotheses, and where each assumption is used. Lean is optional; suggest it only for short algebraic or combinatorial lemmas that carry a lot of weight.
