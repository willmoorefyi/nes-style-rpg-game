# The factory (pass SF)

The factory takes tasks from a queue, runs each in its own worktree with an unattended Claude Code worker, reviews it with a second run, merges reviewed work into local `mainline` through the play gate, and asks the user only for what the user has reserved. Its code and its full plan are in the tools repo: `~/personal/terminal-fantasy-tools/factory/` (`PLAN.md`; the rules every run gets are `STANDING_RULES.md`). Nothing of it is in this repo except this guide; no gate reads the queue.

## For an interactive session

- **Do not write the queue with `bd`.** The queue is beads (`.beads/`, kept out of git through `.git/info/exclude`); the dispatcher is its only writer. Use the commands below, or the review site.
- **File work, do not start it**, when the user says "file this with the factory" or the work can wait: `factory add` (below). A session still does what the user asks it to do directly.
- **Keep the main checkout on `mainline` and clean.** The factory fast-forwards `mainline` there after each batch; a changed or untracked file holds the batch (the site says so). Work in a worktree under `.claude/worktrees/` (never `f-*`, which are the factory's).
- **Working in an area yourself:** `factory claim battle "why"` first, `factory unclaim all` after; the factory starts nothing in a claimed area.
- **The browser has one holder.** Renders go through `factory art submit`; do not drive ChatGPT or Gemini yourself. If the user asks you to, run `factory browser take "who"` first and `factory browser release` after.
- **Never push.** The factory merges locally; pushing is the user's.

`factory` is `~/personal/terminal-fantasy-tools/factory/factory`.

| Command | What |
|---|---|
| `factory status` | The queue by phase; what waits on the user |
| `factory add "title" --desc ... --acceptance ... --area a,b [--guide docs/agents/x.md] [--priority 0-4] [--signoff]` | A ready task. With only a title (and `--desc`) it is a note: triage reads the code and writes the rest |
| `factory art submit PACK --pipeline NAME --check ID [--for BEAD]` | A render request for the art director (checks: `factory/art_checks.json`) |
| `factory answer ID "text"` | Answer a question or sign-off (the review site does this for the user) |
| `factory prio ID N`, `factory drop ID "why"` | Change a priority; drop a task |
| `factory claim AREA [why]`, `factory unclaim ID\|all` | Reserve areas for hand work |
| `factory browser take\|release\|status` | An interactive session's hold on the browser |
| `factory pause [why]`, `factory resume [--ignore-nightly]`, `factory stop` | Stop starting runs; resume; end live runs |

## For the user

The review site is `http://127.0.0.1:4747/` (loopback only): what needs you, each with its reference turned into a form (an option per decision, notes, approve / request changes / reject), the queue, a form for a new task, and your past answers. Every request for input comes with a reference (pictures, options, a recommendation).

## How a task moves

`ready` -> a worker in `.claude/worktrees/f-slot-N` on branch `f/{id}` (sandboxed: it writes only its worktree, the wip folder and `/tmp`; no network; it runs `npm run play` and the tests of what it touched) -> the reviewer (a fresh run that sees only the diff) -> `approved` -> a batch in `f-int` merges the approved branches, runs the world steps when the batch touches the world, then `npm run play` -> fast-forward of `mainline` in the main checkout -> closed. A failing or conflicting branch is dropped from its batch and goes back to its worker. A task labelled `signoff` waits for the user's approval between review and batch.

- **Areas** (`factory/areas.json`: battle, scenes, field, world, maps, data, art-heroes, art-monsters, art-items, ui, tests-infra, docs, tools) are locks: two running tasks never share one. `world` also holds `maps` and `data`.
- **A render** is asked for by a worker (`art_requests` in its result: a pack directory under `$TF_WIP_DIR/packs/`, a pipeline, a check id); the art director draws it in the user's Chrome, the dispatcher checks it, and the worker is run again with the render's path to import it.
- **The tools repo**: a task with area `tools` also gets a worktree of the tools repo on the same branch name; it is merged into the tools repo's `main` after the game batch (never a change to `factory/` itself). A task whose tools branch was left (a `factory/` change, which the user or an interactive session merges by hand, or a merge that was not possible) is still closed, but its change is **not in force** until that merge: its close reason says so (`merged in batch ...; NOT IN FORCE YET ...`), and the review site ("Closed but not in force") and the static page name the task, the branch, its age and the merge command on every tick until the branch is in the tools `main` (`factory/ftools.py`, PLAN.md 24).
- **Removing merged worktrees and branches (housekeeping)**: a worker cannot do it, even with the user's yes (its sandbox keeps `.git/worktrees` read-only apart from its own slot and its permissions refuse `git worktree`). It reports `needs-user` with `housekeeping` in its result: `{"remove": [{"repo": "game" or "tools", "worktree": absolute path, "branch": name}], "close": true}` (a removal names a worktree, a branch or both; `close` closes the task when every removal was done, for a task that is nothing else), and a reference whose option A of every decision is to remove them. The question the user sees ends with the dispatcher's own list of what a yes removes. On an approving answer (`approve`, `yes`, `ok`, or A for every decision) the dispatcher, which runs outside the sandbox, runs `git worktree remove` and `git branch -d` itself, never `--force` or `-D`. It refuses, with the reason, a worktree with a changed or untracked file, a worktree or branch whose commits are not all on `mainline` (`main` in the tools repo), a branch checked out elsewhere, the main checkout, the mainline and the factory's own `f-*` worktrees: once before the user is asked (the run fails with the reason and the worker is run again) and again at the answer (the worker's next run is told what was removed and what was refused). Any other answer removes nothing and goes to the worker as a question's answer does. Ignored files in a removed worktree (its `node_modules`) go with it. Code: `factory/fhouse.py`; tests: `HouseCase`.
- **Captures**: a worker cannot start a browser in its sandbox; it runs the one excluded command `factory/fshot URL --wait MS --shot FILE` against its own dev server (always `?mute=1`).
- **The nightly**: a red check of `npm run verify` becomes a priority 0 task labelled `nightly:{check}`; until its fix merges (the batch also runs `npm run verify -- --only {check}`) no other batch merges.
- **Where things are**: runs and logs `$TF_WIP_DIR/factory/` (`factory.log`, `runs/{id}/{n}/`, `batches/`), references `$TF_WIP_DIR/review/factory/refs/{id}/`, renders `$TF_WIP_DIR/renders/{pipeline}/{job}/`. Two launchd agents: `dev.terminalfantasy.factory` (a dispatcher tick every 2 minutes) and `dev.terminalfantasy.factory-site`.
