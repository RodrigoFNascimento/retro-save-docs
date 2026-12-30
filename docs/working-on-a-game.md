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
4. Try the game before you commit to it, in one session at most. Answer the questions below, and tell the user what the answers mean for the cost. A "no" doesn't rule the game out. If the user drops the game, write the answers in its candidate entry, so that nobody has to find them again.

| Question | What a "no" means |
| --- | --- |
| Does the image match a known release ([`identify-disc`](tooling-disc.md#identify-a-disc-image))? | Nobody can tell which release the results belong to. Look for another image. |
| Does the game run in an emulator that a script can control, up to its first save? | Each experiment needs the user's hands. |
| Does the save share long runs of bytes with RAM ([Match memory to the save](methodology.md#3-match-memory-to-the-save))? | It's packed or rebuilt. Read the code that saves before you test anything. |
| Does an edited save load, or can you find its checksum? | Find the checksum first. No edited save works until then. |
| Do the game's files hold event scripts that a program could read? | The flags need play or code reading. In Suikoden II, most of them came from the scripts. |

Then run [`new-game start`](tooling-docs.md#start-a-game), which creates `games/GAME_NAME/` with a `README.md` and an `evidence-log.md`, and adds its section to the roadmap. Fill in the README's `TODO` lines as Suikoden's does, and drop the roadmap items that don't apply. In the same commit, move what its candidate entry says, if it has one, into the game's `README.md`, and delete the entry: that page lists only games that haven't been started.

## When a game is finished

A game is finished when the save is understood, not when its roadmap items are checked off. Run [`finish-check GAME_NAME`](tooling-docs.md#check-whether-a-game-is-finished) first: it lists the open work, and the rows and pages that you have to read. All four of these must be true:

- Every byte is verified, or its field has a `-why` key that says why no experiment can settle it. "No code was found that uses it" isn't a reason. It's a prediction to test: when the test agrees, the bytes are verified as unused ([Methodology](methodology.md#7-write-up)).
- `spec-coverage --gaps` shows no field that needs work.
- The write-up names no value, bit, or case that an experiment could still test. A byte can count as verified while only some of its bits were tested, so read the write-up's tables too. Look for tables without a Status column: Suikoden's table of growth gains was read from code, and a check of the whole game passed over it.
- No other page describes the game as it was before. Read each mention that `finish-check` lists: summaries, plans, and advice that the finished work proved wrong.

When the roadmap has no open items left for a game, check these points before you say anything about it being done. Add an item for each thing that fails them, and go on. Say "finished" only when all of them hold. Otherwise, give the coverage and say what's left.

When all of them hold, record it with `finish-check GAME_NAME --record`, so that the next session reads only what changed since. Record only a check that you did in full: the script can't tell whether you read the pages. Do the full check in a new session, not in the one that did the work, because its author reads what they meant to write. The session that verified Suikoden's last bytes passed it, and a later one found an untested table and an outdated line in the spec on its first reading. When it already says "Finished", tell the user and stop. When it lists new lines, read those, and record the check again.

Suikoden showed why. Its roadmap listed fields to test but not the unknown ones, so its last item was checked off with 14.6% of the save unknown, and the game was reported as finished. Harvest Moon's roadmap had set a complete map as its goal, and reached 99.4% verified with nothing unknown.

State a game's progress in as few places as you can, because each copy goes stale by itself. Two tables cover the whole project, and other pages link to them. The [README's](../README.md#status) is for people who see the project for the first time: it gives each game's progress in words, and what's left in one plain line, without counts or terms from the method. [Progress in detail](progress.md) holds the counts. Don't put a percentage in the README: Suikoden II's 100% of bytes verified read as a finished game while 57 flags were open. Update a game's line when its progress changes or the work it names is done. `tests/test_doc_status.py` checks the counts against the write-ups and the specs, lets the README say "Finished" only for a game with a recorded check and no open roadmap items, and fails when a started game is still a candidate. It can't check prose, which is why the last point above needs a reader: Suikoden's candidate entry still said "Started" after every byte was verified, although two commits had edited that page since.

### Fields first, then flags

Work in two phases, because they cost different amounts:

1. **Fields.** Map every byte to a field, and verify the fields. Then add the game to the README's status table as usable, and to [Progress in detail](progress.md): tools can use the layout from that day.
2. **Flags and values.** Verify what the bytes hold: event flags, rare values, and single bits. Read the game's scripts before this phase, and as early as you can, because they also show which fields the story uses.

The second phase has no natural end, so give it one. Run one pass over everything that's open, then a second pass with a different method over what the first left. After that, record for each leftover what was tried, as a `-why` key, a status with its reason, or a roadmap item, and ask the user whether to go on or to take another game. Give them the number left and what the last pass settled. The game isn't finished while leftovers could still be tested, so report it as open, not as finished.

### Close a game

Do this when a game is finished, or when the user sets it aside:

1. Run `finish-check`, and record it when the game is finished. When it lists commits since the last update that changed what the layout says, set the date, and add the corrections among them to Changes, as [Write up](methodology.md#7-write-up) says.
2. Ask what took the most time and tokens, which script the next game could use if it took a parameter, and which fields a new game should look for early. Read the game's commits and evidence log for this instead of trusting your memory.
3. Put each answer where the next game will meet it: a lesson in the guide it belongs to, a script's change as a roadmap item under Scripts, and an item that every game needs in the template of [`new-game`](tooling-docs.md#start-a-game). Don't write a separate report: nobody would open it.
4. Run a [process review](process-review.md), whether or not one is due.

## Repeat for each item

1. **Choose.** Take an open `Review:` item first, then the first open item that you can do without the user. Skip an item that says it's on hold. Prefer one that unblocks others. Check [which model should lead it](#let-a-cheaper-model-lead-a-session). If an item is too big for one commit, split it in the roadmap first. If you find missing work, add an item. If no item is open, check [whether the game is finished](#when-a-game-is-finished), and add what's missing. When every item left needs the user, take an open item under Scripts, the general improvements, before you stop: nobody else picks them up.
2. **Look in `local/` before you call an item blocked.** List its `bios/` and `disc/` folders again each session, because files arrive there between sessions. Two PocketStation BIOS dumps sat in `local/bios/` while the roadmap still asked for one.
3. **Try the cheapest source of evidence first:** saves, dumps, and logs you already have; then the disc's data and the game's code; then an automated emulator run; and last, a request to the user.
4. **Do it.** Write down the values you expect before each test. After two attempts at the same obstacle fail for the same reason, record what you tried and move to another item.
5. **Record.** Add the evidence log entry, update the statuses in the write-up, and check off the roadmap item and move it to [Finished items](roadmap-done.md). When part of the item stays open, or a field turns out to be unknown, add a new item for it before you check this one off. Name each field in backticks as the spec does, such as `unknown_2bc`: a test fails when a field that isn't verified has neither a `-why` key nor an open item that names it.
6. **Test and commit.** Run the full test suite with `uv run pytest -n 4`, then commit, one commit per topic. When the item is complete, record what it took with [`item-cost`](tooling-docs.md#add-up-what-an-item-cost). When it says that a [process review](process-review.md) is due, run it before the next item.
7. **Push** when an item is complete, the tests pass, and `git diff --stat origin/main..HEAD` lists only files that [the data policy](legal-and-data.md) allows. The repository is public, so a push publishes them. Never force-push.
8. **Make a new game findable.** After you push the first version of a game's `save-layout.md`, add the game to the repository's GitHub topics, which GitHub search matches: `gh repo edit --add-topic GAME_NAME`. Add its console too when it's the first game of that console. Use the short name people search for, such as `harvest-moon`, in lowercase with hyphens. A search finds a hyphenated topic only when it's typed with the hyphen: `harvest-moon save` found the repository, and `harvest moon save` didn't. GitHub allows 20 topics. Leave the games out of the repository's description, so that it doesn't need an update for each one.
9. **Improve.** Write a lesson in the guide it belongs to when it would save a later session time or prevent a mistake. When you do something by hand for the third time, turn it into a script with a test. Try a script that changes the repository in a throwaway clone first, and run the whole test suite there: that showed that a game started with `new-game` passes every test before any real game was started. Skip lessons that only repeat an existing rule.

## When to ask the user

Collect the questions and requests that come up, and keep working on whatever doesn't depend on them. Stop when every open item depends on the user, or the game is finished. Then send one message that lists everything you need, each with exact steps. Typical needs are:

- A disc image, a first save, or play that edited saves and the emulator can't replace.
- Software to install, with whether it needs administrator rights.
- A choice that changes what the project covers or publishes.
- A result that contradicts a field marked verified, when the evidence can't settle it.
- Whether to go on with flags and values that two passes left open ([Fields first, then flags](#fields-first-then-flags)).

Don't ask for permission to commit, push, write lessons, start subagents, or go on to the next item. The user has given it.

## Keep the cost down

Most of the cost is context, not writing. Over Suikoden II, about 80% of it went to putting text into the context and reading it back on each call, and 18% to what the model wrote. The context held 240,000 tokens on average, and each call reads all of it again. So the three things that count are printing less, making fewer calls, and [starting a new session](#when-to-change-sessions) in time.

- Write long output, such as disassembly, whole reports, and test logs, to a file under `local/scratch/GAME_NAME/`, then search it. Print only what you need to decide the next step.
- Batch commands that don't depend on each other into one call.
- Work on one item at a time. Use a subagent when a search or a long read would fill your context with text you need only a summary of, or when a job suits [a cheaper model](#use-cheaper-models). Don't use one for work that takes a few calls.
- Never let two agents edit the same files, or control the same emulator, at once.
- Keep messages to the user short: what changed, what it means, and what you need.

### Use cheaper models

A cheaper model saves money on work that is large, repetitive, and easy to check. It costs more than it saves when the job is small, because a subagent starts without your context, or when a mistake would go unnoticed.

| Work | Model | How to check it |
| --- | --- | --- |
| Describe hundreds of flags from the scripts' dialogue, sort failed runs by their error, list the facts of a long guide | Smallest | A script checks that every ID is there once and exists. Read a sample of about 20 yourself, and the whole batch again when more than one is wrong. |
| Write a script and its tests from a clear description, run a written list of saves or events in the emulator, search for releases and sources, update pages from finished log entries | Middle | The tests pass, and you read the diff or open the sources. |
| Choose experiments, read disassembly, find out why a run failed twice, decide a field's status, check a push against the data policy | Your own | Don't hand it down. |

Follow these rules:

- What a cheaper model returns is a hypothesis. Only you mark a field verified, after you read the evidence.
- Give it the input file, the output format with one example, and what to do when it isn't sure: say so instead of guessing.
- Have it write its result to a file under `local/scratch/GAME_NAME/` and answer in a few lines. Reading the whole result back costs you what you saved. Its text can hold the game's own dialogue, so check that before you copy any into a page.
- A script beats every model when the rule is exact, such as counting or converting offsets.

### Let a cheaper model lead a session

A cheaper model can also lead the whole session for a routine item, which saves you from explaining the work and reading it back in two contexts. An item is routine when its steps are known before it starts, and its result is easy to check: finding releases and sources, reading guides, testing a list of published offsets, or running a list of events.

Start an open roadmap item with `Routine:` when it's one, as in `- [ ] Routine: test the published offsets.` An item without the word needs the strongest model. Decide it when you write the item, and take the word off when the work turns out to need judgment.

**When you're the strongest model,** hand over a routine item only when it's big enough to pay for the change of session. Do one that takes about 20 calls or fewer yourself. Commit first, propose the session, and don't touch the repository while it runs.

**When you're a middle model,** do only routine items, whoever started you:

1. Log each experiment as usual, but give every new result the status hypothesized, as in `(status: hypothesized, awaiting review)`. Never mark anything verified, and never change a status that's already there.
2. When a result contradicts a verified field, or the same obstacle stops you twice, write down what you saw and leave that part to the review.
3. Check the item off, and add an open item below it that starts with `Review:`. Cite the evidence log entries, and name in backticks each field that waits for its status.
4. Run the tests and commit, but don't push.
5. Go on with the next routine item. When there's none, end the session, and tell the user that the next item needs the strongest model.

**The smallest model doesn't lead sessions.** They need long chains of decisions.

**To review,** read the evidence log entries and the diff, and repeat one or two of the experiments, starting with the most surprising. Then set the statuses, check the `Review:` item off, and push. When a result was wrong, check the rest of that session's results too.

### Measure the saving

Compare the rows of `local/item-costs.md`, which [`item-cost`](tooling-docs.md#add-up-what-an-item-cost) writes, for items of the same kind. No run of this project has measured the saving yet. The first time a cheaper model does a kind of work, write here how many of the results that you checked were wrong, and whether the review cost less than doing the work yourself.

## When to change sessions

The repository is the handoff: a new session must be able to continue from it alone. Commit first, so that a usage limit or a closed session loses at most one item's work.

Move to a new session when an item is finished and either the next one needs little of what you've read, or your context has been summarized, or it holds more than about 200,000 tokens, which `item-cost` prints as "Context now". A new session starts at about 75,000, and pays for itself after roughly 20 calls. Stay when the next item builds on details you haven't written down, or write them down first. The new session's brief needs only the game, the next item, and anything that isn't in the repository, such as local files.
