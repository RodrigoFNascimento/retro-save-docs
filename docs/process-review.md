# Process review

A process review looks at how the work goes, not at a save. A session that works on a game rarely steps back, so a fresh agent does it, on a schedule. It runs without the user.

## When to run it

Run a review when `item-cost` says that one is due, which is after every five completed items, and when you [close a game](working-on-a-game.md#close-a-game). `item-cost --record` says so by itself, and this asks without recording anything:

```powershell
uv run item-cost --review
```

Finish and commit your item first. Only the strongest model runs a review. A session on another model leaves it for the next one.

## How to run it

1. Start one subagent on your own model, without your conversation, and give it the brief below. It only reads.
2. Check the evidence of each proposal yourself. Drop what you can't confirm, and whatever [What a review can't change](#what-a-review-cant-change) rules out.
3. Make the small changes, one commit each, so that the user can revert one alone. Add the larger ones to the roadmap, under Scripts.
4. Undo an earlier change that didn't help.
5. Add a row to [Reviews](#reviews), and record the cost with `item-cost --record "Process review: N changes"`. N counts the changes that you made or put on the roadmap. The next date depends on this name.
6. Tell the user in two or three sentences what changed and why.

This is the brief:

> Review how the work in this repository goes, as docs/process-review.md describes. Read that page, AGENTS.md, and docs/working-on-a-game.md. Then read the commits since the last review in its table, `local/item-costs.md`, and the output of `uv run item-cost --all-sessions --since COMMIT --top 25`, where COMMIT is the last review's "Up to commit". Don't change any file, and don't start an emulator.
>
> Answer these questions, each with evidence such as a commit, a line, or a number:
>
> 1. What cost the most, and was it worth it?
> 2. What was done by hand, repeated, or done over?
> 3. What was reported as done but wasn't checked? Check one such claim yourself.
> 4. Did the changes of the last review help?
> 5. Which rule, page, or step can be removed or shortened, because nothing used it, or because two places say it?
>
> Then propose three changes at most, the most useful first. For each, give the evidence, the exact change, what it should improve, and how the next review can tell. Prefer removing to adding. Propose nothing when nothing is worth it. Answer in under 600 words.

## What a review can't change

These need the user, whatever the review finds:

- What counts as verified: [Rules for claims](../AGENTS.md#rules-for-claims), [When a game is finished](working-on-a-game.md#when-a-game-is-finished), and the tests that check them.
- [The legal and data policy](legal-and-data.md), and what gets published.
- What needs the user's approval, and what a cheaper model may decide.
- The goals of the project, and the choice of games.
- This list, and the limit of three changes.

Put a proposal about one of these to the user, and don't act on it. A process that improves itself to cost less would otherwise weaken its own checks first.

## Reviews

Add the newest first. Give costs as shares or ratios, not amounts, because the repository is public.

| Date | Up to commit | Changes | What they should improve | Did they help? |
| --- | --- | --- | --- | --- |
| 2026-12-30 | c0e82c3 | 1. `item-cost` prints the size of the context, now and on average. | Fewer calls with a large context: 67% of Suikoden II's calls had more than 200,000 tokens, and the average was 240,625. | Not known yet |
| | | 2. `item-cost --top` names commands without a description, and the brief reads every session since the last review. | A review sees what filled the context: 19 of the 25 largest results had no name. | The names show on the same sessions. The next review can tell whether the brief works as written |
| | | 3. A roadmap item for the scratch helpers that ran most. | Fewer calls to scripts in `local/scratch/`: four of them ran almost 800 times in Suikoden II's work. | Not known yet |
