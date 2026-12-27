# Issue tracker: GitHub

This file came with the kit. It holds what the set-up of Matt Pocock's skills would have asked for, so nobody runs that set-up in this repository. A skill reads it when it needs an issue.

Issues live in this repository's GitHub Issues. Use the `gh` command line for all of it.

- Read an issue: `gh issue view <number> --json number,title,body,labels,comments`
- List the open ones: `gh issue list --state open`
- Comment on one: `gh issue comment <number> --body "..."`
- Create one: `gh issue create --title "..." --body-file <file>`

## What an issue is here

- **A ticket** is one of exactly three, in the order of `README.md`. Its title starts `Ticket 1:`, `Ticket 2:` or `Ticket 3:`, and it has the four headings of the Ticket form in `.github/ISSUE_TEMPLATE/ticket.yml`. The student writes its acceptance criteria. Do not split, merge or reorder the three.
- **A finding** is one golden question that failed, with the headings of the Finding form in `.github/ISSUE_TEMPLATE/finding.yml`.
- **The specification** of the whole assistant is the file `docs/spec.md`, which the student writes. It is never an issue.

## When a skill says "publish to the issue tracker"

Do not draft one and do not publish one. Tickets and findings are the student's own work and are marked: name the form, and stop.

## When a skill fetches a ticket, or reviews a change against its specification

The specification of a change is the issue that its branch is named for: the branch `<issue-number>-<short-slug>` belongs to issue `#<issue-number>`. Read that issue as above. `docs/spec.md` covers all three tickets, so a change that builds one ticket is not measured against the whole of it.

## Pull requests

A pull request is not a request for work here. Each one closes one issue, and a person merges it.
