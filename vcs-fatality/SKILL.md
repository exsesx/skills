---
name: vcs-fatality
description: >-
  Writes commits and pull requests in the repository's own style, or in the
  user's personal style when the repository has none, then commits, pushes, or
  opens the PR as asked. Use when the user invokes vcs-fatality or asks to
  write a commit message or PR text, commit, push, or create or update a pull
  request. Do not use it for status, diff review, branch management, stash,
  pull, merge, rebase, or conflict resolution unless the same request also asks
  for a commit, push, or PR.
---

# VCS Fatality

Do the Git step the user asked for, in the style the repository uses.

## Do what was asked, without ceremony

- A request to commit, push, or open a PR is the approval to do it. Do not ask
  again, write a plan or todo list, or narrate each step.
- Do only the steps named. Commit does not imply push, and push does not imply
  a PR. Opening a PR includes pushing the commits it needs, but not making new
  ones. "Do not push" always wins.
- "Draft", "write", or "show me first" means text only: show it and wait.
- Ask only when the scope or destination is unclear, or when a rule under
  Safety says to. Ask one question and say what you found.
- Do not run builds or tests unless the user or the repository's instructions
  require it. Hooks still run.

## Choose the style

Take each part of the style (prefix, ticket, casing, length, body, sections)
from the first source that settles it:

1. what the user says now, including "use my style"
2. written rules: agent instructions, `CONTRIBUTING`, commitlint or similar
   config, a commit template, or a PR template
3. what people in the repository actually do
4. my style, below

Look once per repository and reuse the answer for the rest of the task. Skip
the lookup when there is nothing to write, such as push-only.

**Commits:** read about 20 recent subjects with authors, and a few bodies if
this commit needs one:

```bash
git log --no-merges -20 --format='%an: %s'
```

**PRs:** look for a template first. Check the root, `docs/`, and `.github/`,
in any letter case, including a `PULL_REQUEST_TEMPLATE/` folder. Without one,
read recent merged PRs:

```bash
gh pr list --state merged --limit 10 --json title,body,author
```

**Branches:** only when asked to create one, and only when the user gave no
name, check recent branch names. Ignore the remote prefix and `origin/HEAD`.

Something counts as a convention when most recent human-written entries share
it, for example `feat(api): add export` or `ABC-12::Add export`. Ignore bots,
merges, and releases. If entries are mixed or too few to tell, there is no
convention: use my style and do not ask about it. A repository can settle one
part and leave the rest to my style.

Reuse a scope or area name from the history when one fits. If none does, leave
an optional scope out, or name the folder or component when it is required.

When the convention needs a ticket ID, take it from the user, the branch name,
or the task. If there is none, use the placeholder the repository uses for
such work, or ask. Never invent one.

## My style

**Commits**

- lowercase imperative subject that says what changed, up to 72 characters
- no `feat:` or `fix:` prefix, and no ticket ID unless given
- no period at the end of the subject, bullets, or a short body
- a body only when the reason is not obvious, something breaks, or there are
  several distinct changes; use `- ` bullets, wrapped near 72 characters
- keep the casing of proper names, acronyms, identifiers, and filenames

```text
replace Diffview with codediff and float the command line

- use codediff.nvim for diffs, including from Neogit
- pad the message window by one column
```

**Pull requests**

- title in the same style as a commit subject
- body is `## Summary` with short bullets that say what changed and why
- no test plan unless the user or a template asks for one

**Branches:** `feature/`, `fix/`, or `chore/` plus two to six lowercase words
in kebab case.

## Commit

1. Check the branch, status, and the full diff of what will be committed.
2. Stage only that scope. If something is already staged and the request does
   not say otherwise, commit just the staged changes. Leave other work alone.
3. Split independent changes when asked, or when one commit would hide them.
4. Commit, then check that the result holds what you intended.

Make no empty commits. If the staged diff or branch changed after the message
was written, look again before committing.

## Push

Check the remote, the target branch, and the exact commits going out. Push,
then confirm with `git ls-remote` that the remote branch is at your commit.
Set the upstream on a new branch. Never touch uncommitted files.

## Pull request

- Base: the one the user names, then the branch's configured merge base, then
  the repository's default branch.
- Check for an open PR from the same branch first. If there is one, report it
  and offer an update instead of creating a second.
- Write from the full `base...head` diff and its commits, not just the last
  commit. Leave out uncommitted work.
- Fill in a template as written: keep its sections and order. Do not invent
  tests, issues, or impact.
- Open it as ready unless the user says draft. Assign `@me`, and add only
  existing labels that clearly fit (`gh label list --limit 1000`), unless the
  user says otherwise.
- Pass a multi-line body through a file. Afterward, check the PR's base, head
  commit, and draft state, and give the user the link.

## Safety

Stop and ask before any of these, unless the user asked for that exact action.
"Commit everything" does not cover them:

- committing something that looks like a secret (`.env*`, keys, tokens) or an
  unexpectedly large generated file; name the file, never print its value
- rewriting pushed history, force-pushing, discarding work, or deleting a
  branch
- working on a detached `HEAD` or during a merge, rebase, cherry-pick, or
  bisect, unless the request is about that operation

Never bypass hooks or signing. If a hook, signature, login, or push fails, keep
everything as it is, skip the steps that depend on it, and report the error. A
rejected push is not permission to pull, rebase, or force.
