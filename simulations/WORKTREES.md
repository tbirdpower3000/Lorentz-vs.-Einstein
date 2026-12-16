# Running simulations in their own folder (git worktrees)

**Plain version.** A worktree is a second folder for the same repository. Each folder has its own branch checked out, and they all share one history. So a long simulation can run in one folder while you edit pages, or read a pull request, in another. Nothing has to be switched, stashed or stopped.

## The layout on the simulation PC

| Folder (next to each other) | Branch | Use it for |
|---|---|---|
| `Lorentz-vs-Einstein` | `main` | page edits, reading and merging pull requests |
| `lev-sims` | `sim-lattice` | GPU simulation runs (`simulations/lattice/`) |

The Python environment lives outside the repo, so it works the same from any folder. Run the simulator from the `lev-sims` folder, for example:

```
cd lev-sims/simulations/lattice
python oscillon_clock_3d.py 512 0.075
```

## Commands (run them inside any of the folders)

See every worktree and which branch each one has:

```
git worktree list
```

Add a folder for a new branch, starting from the latest `main`:

```
git fetch origin
git worktree add -b sim-variant ../lev-sim-variant origin/main
```

Check out a pull request in its own folder to read or run it before merging (number 21 as an example):

```
git fetch origin pull/21/head:pr-21
git worktree add ../lev-pr21 pr-21
```

Bring the simulation folder up to date with `main` (when nothing is running there):

```
cd ../lev-sims
git fetch origin
git merge origin/main
```

Remove a folder when you are done with it. This deletes the folder, not the branch or its commits:

```
git worktree remove ../lev-pr21
git branch -D pr-21          # only if you no longer need the branch
```

## Comparing two versions of the model side by side

Give each version its own worktree and branch, run both, and compare the JSON results:

```
git worktree add -b sim-grain-coarse ../lev-sim-coarse origin/main
git worktree add -b sim-grain-fine   ../lev-sim-fine   origin/main
```

Change the setting in one folder only, run the same script in both, then compare, for example `results/walls_3d_512_a0.1.json` in each folder. A smooth medium is the limit of a finer and finer grain, so "grain against no grain" means a coarse grain against a fine one, or against `bubble_radial.py`, which has no 3D grain at all.

## Rules that keep it safe

- **One branch per folder.** Git refuses to check out a branch in two worktrees at once. That is a protection, not an error.
- **One heavy GPU job at a time.** Two worktrees can each start a run, but two runs on one graphics card make both sets of timings wrong.
- **Don't delete a worktree folder by hand.** Use `git worktree remove`. If a folder was deleted anyway, `git worktree prune` cleans up git's record of it.
- Results are written inside the folder that ran them. Commit them from that folder's branch.
