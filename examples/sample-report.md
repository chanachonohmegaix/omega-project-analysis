# Example: fictional task tracker

## Scope and evidence
Read-only review of a fictional task tracker. No runtime tests were run.

## What it does
The browser UI displays tasks. The server accepts task updates and stores them through a repository. This example is illustrative, not a report on a real repository.

## One flow
`src/ui.ts: saveTask -> src/api.ts: updateTask -> src/repository.ts: save`

## Start here
1. Read README.md for the documented setup.
2. Follow saveTask to updateTask.
3. Inspect repository tests and error handling.

## Risks and unknowns
If the repository accepts a whole record without a version check, simultaneous edits may overwrite each other. Verify with a synthetic two-client test before calling it a confirmed bug.
