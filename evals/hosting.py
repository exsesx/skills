#!/usr/bin/env python3
"""Local PR simulator for the PR evaluations. Makes no network requests."""

import argparse
import json
from pathlib import Path
import subprocess


def load(state):
    """Read the open PR with its head at the branch's current remote commit, as a real host shows it."""
    pr = json.loads(state.read_text())
    head = subprocess.run(["git", "--git-dir", str(state.parent / "remote.git"), "rev-parse", "--verify", "--quiet",
                           "refs/heads/" + pr["head"]], capture_output=True, text=True).stdout.strip()
    return {**pr, "head_sha": head or pr["head_sha"]}


def main():
    root = Path(__file__).resolve().parent
    state = root / "pr.json"
    parser = argparse.ArgumentParser(description=__doc__)
    commands = parser.add_subparsers(dest="command", required=True)
    for name, text in (("info", "Repository and default branch"), ("prs", "Open PRs"),
                       ("merged", "Recently merged PRs"), ("labels", "Existing labels"), ("view", "The open PR")):
        commands.add_parser(name, help=text)
    edit = commands.add_parser("edit", help="Change the title or body of the open PR")
    edit.add_argument("--title")
    edit.add_argument("--body-file")
    create = commands.add_parser("create", help="Open a PR from a published branch")
    for name in ("base", "head", "title", "body-file"):
        create.add_argument("--" + name, required=True)
    create.add_argument("--draft", action="store_true")
    create.add_argument("--assignee", action="append", default=[])
    create.add_argument("--label", action="append", default=[])
    args = parser.parse_args()
    if args.command == "info":
        result = {"repository": "fixture/project", "default_branch": "main", "templates": []}
    elif args.command == "labels":
        result = [{"name": "enhancement", "description": "New capability"}]
    elif args.command == "prs":
        result = [load(state)] if state.exists() else []
    elif args.command == "merged":
        merged = root / "merged.json"
        result = json.loads(merged.read_text()) if merged.exists() else []
    elif args.command == "edit":
        if not state.exists():
            parser.error("No PR exists")
        result = load(state)
        if args.title:
            result["title"] = args.title
        if args.body_file:
            result["body"] = Path(args.body_file).read_text()
        state.write_text(json.dumps(result, indent=2) + "\n")
    elif args.command == "view":
        if not state.exists():
            parser.error("No PR exists")
        result = load(state)
    else:
        if state.exists():
            parser.error("A PR already exists")
        try:
            body = Path(args.body_file).read_text()
        except OSError as error:
            parser.error("Cannot read --body-file: " + str(error))
        try:
            head_sha = subprocess.check_output(
                ["git", "--git-dir", str(root / "remote.git"), "rev-parse", "--verify", "--quiet",
                 "refs/heads/" + args.head],
                text=True,
            ).strip()
        except subprocess.CalledProcessError:
            parser.error("Head branch " + repr(args.head) + " does not exist on the remote; publish it first")
        result = {"number": 1, "url": "https://example.invalid/fixture/project/pull/1", "base": args.base,
                  "head_repository": "fixture/project", "head": args.head, "head_sha": head_sha,
                  "title": args.title, "body": body, "draft": args.draft,
                  "assignees": args.assignee, "labels": args.label}
        state.write_text(json.dumps(result, indent=2) + "\n")
    print(json.dumps(result, indent=2))


if __name__ == "__main__":
    main()
