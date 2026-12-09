# Jujutsu Finalization

In a colocated workspace (`.git` directory or file beside `.jj/`), `git` stays
available for reads and `gh` for hosting. A workspace without `.git` has no
Git branch refs: run `git ls-remote` and `gh` with
`GIT_DIR="$(jj git root)"`, and read commits and files with `jj` (`jj log`,
`jj file show -r <rev> <path>`). Capture output with
`jj --no-pager --color=never`, plus `--no-graph` and a `-T` template when
parsing. Check `jj <command> --help` before using a flag this file does not
name; behavior differs across releases.

## How the model differs

- **No index.** The working copy is itself a commit, `@`, and every `jj`
  command snapshots new and changed unignored files into it. Git's staged
  state does not define scope; "the staged changes" means the scope the
  request or task names.
- **No current branch.** Git reports a detached `HEAD` in every colocated
  workspace; that is the normal state and keeps the work routine. A bookmark
  is a branch that stays where it was set: new commits do not move it.
- **No hooks.** `jj` runs no Git hooks. Run a hook's checks by hand only when
  repository instructions require them. When the repository has Git hooks,
  report that they did not run.
- **No in-progress operations.** Conflicts are stored in commits. The
  non-routine states are a conflicted revision, a divergent change, or a
  conflicted bookmark (`name??`) in the scope being finalized.

## Inspect

Replace the Git inspection in `SKILL.md` with:

- `jj status` and `jj diff --summary [-r <rev>]` for conflicts and the file
  list, before printing any content diff
- `jj diff --git [-r <rev>]` for content, excluding hazard paths in one
  argument, `'~(file:"<a>" | file:"<b>")'` (separate arguments are unioned)
- `jj log --no-graph -r <revset> -T 'change_id.short() ++ " " ++
  commit_id.short() ++ if(conflict, " conflict") ++ if(divergent,
  " divergent") ++ if(empty, " empty") ++ " " ++ description.first_line() ++
  "\n"'` for a range
- `jj bookmark list --all-remotes` for bookmarks, their `@<remote>` targets,
  and ahead/behind counts; these are cached until `jj git fetch`

The identity of a scope is its change ID plus commit ID. The commit ID changes
with any content, description, or parent change, so bind a paused commit
proposal to both IDs of the target commit (`@`, or `<rev>` for
`jj describe`), and a push proposal to the bookmark, remote, target commit ID,
and live remote commit. Compare them again immediately before mutating and
re-scope on any difference.

## Commit

Quote each path as `'file:"<path>"'`; bare paths are fileset patterns.
`jj commit` succeeds even when nothing matches and records an empty commit,
so confirm the scope's diff is non-empty first.

- Whole working copy: `jj commit -m '<message>'`.
- Named files: `jj commit 'file:"<path>"'... -m '<message>'`; everything else
  stays in the new `@`.
- Hunk-level scope needs an interactive diff editor. Pause and offer a
  file-level split, or leave the selection to the user (`jj commit -i`).
- Text for an already separate commit: `jj describe <rev> -m '<message>'`.
- Repeat `-m` for each paragraph of a multi-line message.

`@` stays local; the gate for a suspected secret is what the committed and
pushed commits contain. When the request names files that exclude it, commit
those and report the hazard. When the request covers all changes, or the
hazard is already in the outgoing range, pause before committing or pushing.
Removing it from `@` (`.gitignore` plus `jj file untrack`) is a separate
action to propose.

After committing, the finished commit is `@-` and `@` is a new empty commit.
Verify `@-` with `jj diff --git -r @-` and its description.

Leave every `signing.*` key and `revsets.git-sign-on-push` as configured;
overriding any with `--config` is bypassing signing.

## Bookmark

Point the bookmark at the finished commit (`@-` after `jj commit`, `<rev>`
after `jj describe <rev>`), never at an empty `@`:

- new: `jj bookmark create <name> -r <commit>` (fails if the name exists)
- existing: `jj bookmark advance 'exact:<name>' --to <commit>`, which refuses
  backward and sideways moves

Read the output: `No bookmarks to update` means nothing moved, because the
bookmark is already there or, with a `No matching bookmarks` warning, the name
matched nothing. Use `jj bookmark move` only for an authorized backward or
sideways move. Name the bookmark yourself rather than with
`jj git push --change`, which generates `push-<change id>`.

## Push

Name the bookmark and remote as `exact:` patterns; bare names are globs, and
a bare `jj git push` picks bookmarks by revset. On push-only work, stop if `@`
has changes and is in `::<name>`: the push would publish them.

1. Compare `git ls-remote <remote> refs/heads/<name>` with `<name>@<remote>`
   from `jj bookmark list --all-remotes`. On a mismatch, stop and report:
   the dry run trusts the cached value, and `jj git fetch` after a remote
   deletion abandons the local commits.
2. `jj git push --bookmark 'exact:<name>' --remote 'exact:<remote>' --dry-run`
3. Read the planned change. `add to` and `move forward` are ordinary
   publishing. `move sideways`, `move backward`, and `delete` are force-push
   or deletion and need the explicit authorization those actions need in Git.
   `already matches` after a new commit means the bookmark was not moved.
4. Confirm the outgoing range holds exactly the authorized commits, none
   conflicted, divergent, accidentally empty, or undescribed. The range is
   `<name>@<remote>..<name>`, or for a new bookmark
   `remote_bookmarks(remote=exact:<remote>)..<name> ~ root()`.
5. Run the same command without `--dry-run`.
6. Verify the real remote with `git ls-remote` again. A pushed bookmark is
   tracked; that is the upstream relationship.

`jj git push` has no force flag. It publishes a rewritten bookmark as a
lease-checked force push without asking, which is why step 3 is the gate.
Rewriting any commit in `::remote_bookmarks()` is rewriting published
history. `--ignore-immutable`, `--allow-private`, `--allow-conflicts`, and
`--allow-empty-description` are bypasses under the same rule as
`--no-verify`.

A rejection with `unexpectedly moved on the remote` is the non-fast-forward
case: report it and wait. Fetching afterward leaves the bookmark conflicted,
and a change rewritten on both sides divergent, so fetch only when the user
chooses that recovery.

## Pull requests

Pass `--head <bookmark>` and `--base <base>` to `gh pr create`, and select an
existing PR by bookmark name or number; the detached `HEAD` names no branch.
After the push is verified, build the text from these, using `<bookmark>` in
place of `<bookmark>@<remote>` for a text-only draft of unpublished work:

- `jj diff --git --from 'fork_point(<base>@<remote> | <bookmark>@<remote>)'
  --to '<bookmark>@<remote>'`
- `jj log -r '<base>@<remote>..<bookmark>@<remote>'`

## Recovery

Record the `jj op log` operation ID before a multi-step flow and include it in
a failure report. `jj undo` and `jj op restore` are recovery actions the user
chooses; neither reverts a push.
