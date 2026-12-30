---
name: work-on
description: Work on a game's save documentation on your own until you need the user. Use when the user says "work on GAME", "continue GAME", or asks you to pick up the next roadmap item.
argument-hint: GAME
---

Work on this game: $ARGUMENTS

If no game is named, take the one in `docs/roadmap.md` whose section has open items and the most recent commits.

Read `docs/working-on-a-game.md` and follow it. These points are specific to Claude Code:

- To change sessions in the desktop app, propose the next session with `start_session` and `initiation` "own_initiative". The user starts it by clicking its card. Give it this brief: "Use the work-on skill for GAME", the next roadmap item, and any local files it needs. Share the checkout, because the game data in `local/` is git-ignored and missing from a new worktree. After you propose it, end your turn, so that two sessions don't edit the same files.
- Where `start_session` isn't available, tell the user to start a session and type `/work-on GAME`.
- For [cheaper models](../../../docs/working-on-a-game.md#use-cheaper-models), set the Agent tool's `model`: `haiku` is the smallest and `sonnet` the middle one. When a whole roadmap item suits a cheaper model, say so when you propose its session, so that the user can choose the model.
- Run commands that take more than about two minutes in the background, and do other work on the item while they run.
