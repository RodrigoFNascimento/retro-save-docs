---
name: work-on
description: Work on a game's save documentation on your own until you need the user. Use when the user says "work on GAME", "continue GAME", or asks you to pick up the next roadmap item.
argument-hint: GAME
---

Work on this game: $ARGUMENTS

If no game is named, take the one in `docs/roadmap.md` whose section has open items and the most recent commits.

Read `docs/working-on-a-game.md` and follow it. These points are specific to Claude Code:

- Your system prompt names your model. Opus and Fable are the strongest models of the guide, Sonnet is the middle one, and Haiku the smallest. Before you start an item, follow [Let a cheaper model lead a session](../../../docs/working-on-a-game.md#let-a-cheaper-model-lead-a-session):
  - On Opus or Fable, propose the session for a big routine item with `model` set to the current Sonnet model, such as `claude-sonnet-5-6`. Say on the card's line that it runs on Sonnet. When the session's note says that it's done, do its `Review:` item. Keep your own session for this instead of starting another.
  - On Sonnet, do routine items only. You can't propose a session on a stronger model, because the app ignores a higher `model`. When the next item needs one, and no Opus session proposed yours, tell the user to start a session with Opus selected and type `/work-on GAME`. If one did, end your turn: the user goes back to it.
  - On Haiku, stop and ask the user to select Opus or Sonnet.
- To change sessions in the desktop app, propose the next session with `start_session` and `initiation` "own_initiative". The user starts it by clicking its card. Leave `model` out unless the item is routine. Give it this brief: "Use the work-on skill for GAME", the next roadmap item, and any local files it needs. Share the checkout, because the game data in `local/` is git-ignored and missing from a new worktree. After you propose it, end your turn, so that two sessions don't edit the same files.
- Where `start_session` isn't available, tell the user to start a session and type `/work-on GAME`.
- For [subagents on cheaper models](../../../docs/working-on-a-game.md#use-cheaper-models), set the Agent tool's `model`: `haiku` is the smallest and `sonnet` the middle one.
- Run commands that take more than about two minutes in the background, and do other work on the item while they run.
