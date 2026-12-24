# Sync, conflicts, and stashes

## Bring a branch up to date

"Pull" means the branch's own upstream. "Update from main" means the base.

1. Note the current commit, so you can return to it, and fetch. Bring in the branch's own remote commits first: fast-forward, or
   `git pull --rebase`, which replays only commits that were never pushed.
2. For the base, use the method the user names, then a written rule. Otherwise
   rebase a branch that was never pushed, and merge the base into one that was.
   A linear history or a `pull.rebase` setting is not a reason to rewrite a
   pushed branch.
3. Run it without an editor and with local edits set aside:
   `git merge --no-edit --autostash <base>` or `git rebase --autostash <base>`.
   Git restores the autostash itself when the operation finishes or is aborted,
   so ignore its hint to run `git stash pop`. If some edits were staged, use a stash as below, since autostash forgets
   that.

Done when the branch contains the target's latest commit and local edits are as
they were. The result stays local unless the request includes a push, so say
that.

## Publish a rebased branch

"Rebase and push" covers the force-push when every replaced commit is the
user's own. Ask when someone else has commits on the branch, and never force
the default branch. Name the remote commit you reviewed, so a newer one is
safe:

```bash
git push --force-with-lease=<branch>:<reviewed-commit> <remote> <branch>
```

## Resolve conflicts

Work out what each side was for from its commits, and keep both intents.
Regenerate lockfiles and generated files with their own tool. Ask when the two
sides want different behavior.

Run `git diff --check` on each file before staging it, because staged markers
no longer show up there. Then finish with
`git -c core.editor=true merge --continue`, or the same for a rebase or
cherry-pick. This needs no editor and drops the `# Conflicts:` lines.

Done when every conflicted file has been read as a whole, `git ls-files -u` is
empty, and the operation is finished. Report any resolution that took judgment.

## Stash

Save with `git stash push -u -m "<what it holds>"`, which includes new files.
Restore with `git stash pop --index`, which also restores what was staged and
keeps the stash if it conflicts. Touch only the stash the task is about.
