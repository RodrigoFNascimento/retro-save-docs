# Working on a game

This guide is the routine an AI agent follows when the user says "work on GAME". You choose the work, do it, and keep going until [the game is finished](#when-a-game-is-finished) or only the user can move it forward. The goal is to understand the whole save. The roadmap is only the plan for it. [Methodology](methodology.md) says how to run the experiments themselves.

## Start

1. Run `git status` and `git log --oneline -5`. If a session that stopped early left changes, read them, then finish and commit them or explain why you don't.
2. Search [the roadmap](roadmap.md) for the game's open items, marked `- [ ]`.
3. Read the game's `README.md`, and in its evidence log only the entries that the next item cites.
4. List the game's folders under `local/games/`. An item that asks for a disc or a save may no longer wait for anything: Suikoden's first release sat there while its roadmap item still asked for it.

If the game has no folder yet, make these checks before you create one:

1. Read its entry in [Candidate games](candidate-games.md). A game that isn't listed there can still be started: the other checks matter more for it, because nobody has searched for its layout yet.
2. Search again for a public save layout or editor, and include the game's Japanese title. If a complete layout exists, tell the user, add the game to [Already covered elsewhere](candidate-games.md#already-covered-elsewhere), and don't start it unless the user still wants it. If a partial one exists, cite it in the game's `README.md`, and treat its offsets as hypotheses.
3. Look for its disc or cartridge image under `local/`. If there is none, ask the user for it, and say which releases exist. Meanwhile, do the work that doesn't need it, such as [collecting existing knowledge](methodology.md#1-collect-existing-knowledge).

Then run [`new-game start`](tooling.md#start-a-game), which creates `games/GAME_NAME/` with a `README.md` and an `evidence-log.md`, and adds its section to the roadmap. Fill in the README's `TODO` lines as Suikoden's does, and drop the roadmap items that don't apply. In the same commit, move what its candidate entry says, if it has one, into the game's `README.md`, and delete the entry: that page lists only games that haven't been started.

## When a game is finished

A game is finished when the save is understood, not when its roadmap items are checked off. Run [`finish-check GAME_NAME`](tooling.md#check-whether-a-game-is-finished) first: it lists the open work, and the rows and pages that you have to read. All four of these must be true:

- Every byte is verified, or its field has a `-why` key that says why no experiment can settle it. "No code was found that uses it" isn't a reason. It's a prediction to test: when the test agrees, the bytes are verified as unused ([Methodology](methodology.md#7-write-up)).
- `spec-coverage --gaps` shows no field that needs work.
- The write-up names no value, bit, or case that an experiment could still test. A byte can count as verified while only some of its bits were tested, so read the write-up's tables too.
- No other page describes the game as it was before. Read each mention that `finish-check` lists: summaries, plans, and advice that the finished work proved wrong.

When the roadmap has no open items left for a game, check these points before you say anything about it being done. Add an item for each thing that fails them, and go on. Say "finished" only when all of them hold. Otherwise, give the coverage and say what's left.

Suikoden showed why. Its roadmap listed fields to test but not the unknown ones, so its last item was checked off with 14.6% of the save unknown, and the game was reported as finished. Harvest Moon's roadmap had set a complete map as its goal, and reached 99.4% verified with nothing unknown.

State a game's progress in as few places as you can, because each copy goes stale by itself. The README's status table is the one for the whole project, and other pages link to it. `tests/test_doc_status.py` checks the table against the write-ups and the specs, and fails when a started game is still a candidate. It can't check prose, which is why the last point above needs a reader: Suikoden's candidate entry still said "Started" after every byte was verified, although two commits had edited that page since.

## Repeat for each item

1. **Choose.** Take the first open item that you can do without the user. Prefer one that unblocks others. If an item is too big for one commit, split it in the roadmap first. If you find missing work, add an item. If no item is open, check [whether the game is finished](#when-a-game-is-finished), and add what's missing.
2. **Look in `local/` before you call an item blocked.** List its `bios/` and `disc/` folders again each session, because files arrive there between sessions. Two PocketStation BIOS dumps sat in `local/bios/` while the roadmap still asked for one.
3. **Try the cheapest source of evidence first:** saves, dumps, and logs you already have; then the disc's data and the game's code; then an automated emulator run; and last, a request to the user.
4. **Do it.** Write down the values you expect before each test. After two attempts at the same obstacle fail for the same reason, record what you tried and move to another item.
5. **Record.** Add the evidence log entry, update the statuses in the write-up, and check off the roadmap item. When part of the item stays open, or a field turns out to be unknown, add a new item for it before you check this one off. Name each field in backticks as the spec does, such as `unknown_2bc`: a test fails when a field that isn't verified has neither a `-why` key nor an open item that names it.
6. **Test and commit.** Run the full test suite in parallel parts, then commit, one commit per topic.
7. **Push** when an item is complete, the tests pass, and `git diff --stat origin/main..HEAD` lists only files that [the data policy](legal-and-data.md) allows. The repository is public, so a push publishes them. Never force-push.
8. **Make a new game findable.** After you push the first version of a game's `save-layout.md`, add the game to the repository's GitHub topics, which GitHub search matches: `gh repo edit --add-topic GAME_NAME`. Add its console too when it's the first game of that console. Use the short name people search for, such as `harvest-moon`, in lowercase with hyphens. A search finds a hyphenated topic only when it's typed with the hyphen: `harvest-moon save` found the repository, and `harvest moon save` didn't. GitHub allows 20 topics. Leave the games out of the repository's description, so that it doesn't need an update for each one.
9. **Improve.** Write a lesson in the guide it belongs to when it would save a later session time or prevent a mistake. When you do something by hand for the third time, turn it into a script with a test. Skip lessons that only repeat an existing rule.

## When to ask the user

Collect the questions and requests that come up, and keep working on whatever doesn't depend on them. Stop when every open item depends on the user, or the game is finished. Then send one message that lists everything you need, each with exact steps. Typical needs are:

- A disc image, a first save, or play that edited saves and the emulator can't replace.
- Software to install, with whether it needs administrator rights.
- A choice that changes what the project covers or publishes.
- A result that contradicts a field marked verified, when the evidence can't settle it.

Don't ask for permission to commit, push, write lessons, start subagents, or go on to the next item. The user has given it.

## Keep the cost down

- Write long output, such as disassembly, whole reports, and test logs, to a file under `local/scratch/GAME_NAME/`, then search it. Print only what you need to decide the next step.
- Batch commands that don't depend on each other into one call.
- Work on one item at a time. Use a subagent when a search or a long read would fill your context with text you need only a summary of, or when a mechanical job suits a cheaper model. Don't use one for work that takes a few calls.
- Never let two agents edit the same files, or control the same emulator, at once.
- Keep messages to the user short: what changed, what it means, and what you need.

## When to change sessions

The repository is the handoff: a new session must be able to continue from it alone. Commit first, so that a usage limit or a closed session loses at most one item's work.

Move to a new session when an item is finished and either the next one needs little of what you've read, or your context has been summarized. Stay when the next item builds on details you haven't written down, or write them down first. The new session's brief needs only the game, the next item, and anything that isn't in the repository, such as local files.
