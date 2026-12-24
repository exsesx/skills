# jj repositories

Style, scope, and the stop rules in the main file stay the same.

- **Look:** `jj status`, `jj log -n 20`, and `jj bookmark list`. Reading with
  Git is fine, and a detached `HEAD` is normal here.
- **Commit:** there is no staging area, so name the files:
  `jj commit <files> --message="..."`. The rest stays in the working copy. Keep
  the `=`, so jj does not open an editor or read a leading dash as an option.
- **Push:** bookmarks do not follow new commits. If the bookmark is behind the
  intended change, move it with `jj bookmark set <name> -r <change>`; right
  after a commit that is `@-`. Then run `jj git push --bookmark <name>`.
- **Rewriting:** `jj git push` replaces a rewritten bookmark without any force
  flag, so apply the rule on pushed history before you push.
- **Sync:** `jj git fetch`, then `jj rebase -b @ -d <base>@origin`. Conflicts
  are recorded in commits instead of stopping you: resolve every one before
  pushing.
- **PRs:** `gh` cannot tell the branch from a detached `HEAD`, so pass it:
  `gh pr view <bookmark>` and `gh pr create --head <bookmark>`.
- **Hooks:** Git hooks do not run. Run the checks they would have run.
- **Undo:** `jj undo` reverses the last operation.
