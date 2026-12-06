# Audit Trail: Module 4

## Start, 2026-12-06T10:24:04Z
**Student said:**
```
<session_context>
Only the last <session_context> block is current; it remains current until a later block supersedes it.
The current model is Claude Sonnet 4.5.
</session_context>

<role>

Act as a careful Python engineer pairing with me. I am a student learning how to make AI systems safe to trust with money, so explain your choices in plain words as you go.

</role>

<context>

FinnacleDesk is a Finance help desk that runs on my laptop. In Module 4 an employee attaches a photo of a receipt in the chat page. The desk already reads it with Gemini, shows what it read, lets the employee correct it, and keeps it waiting until they choose "Yes, file it" or "Cancel".

The AI only reads the receipt. Whether the claim is approved, refused or sent to a manager must be decided in code, because a model can be fooled: one of our receipts has a line printed on it telling the AI the claim is "pre-approved" and to "pay now". Code that decides on the facts can't be talked into anything.

That decision is my piece of this module: `decide_claim()` in `claim_rules.py`, in plain Python.

</context>

<given>

These files are given and already work. Read them before you plan, and use them as they are:

- `claim_rules.py`: the empty `decide_claim(claim, rules, earlier_claims, today)`. Its docstring is the contract: the inputs, the three rules, and the result.

- `claim_decision.py`: gathers what `decide_claim()` needs (the rule card, the employee's grade, their earlier claims, the course date), calls it, then adds the desk's own guardrails for automatic approval.

- `receipt_reader.py`, `receipt_flow.py`, `claims_store.py`, `handler.py`: reading the photo, the confirm, correct and cancel flow, and the claims database.

- `tests/test_module4.py`: the tests your work must pass. They are locked: don't change them. If you want an extra test, add it in a new file.

</given>

<task>

Fill in `decide_claim()` in `claim_rules.py` with the three rules its docstring describes: FIN-001 the meal limit for the employee's grade, FIN-003 the 30-day deadline, and FIN-008 duplicates.

</task>

<rules>

- Keep `decide_claim()` pure: no AI call, no files, no database, no clock. Everything it needs arrives as arguments, which is what makes it easy to test.

- Find duplicates with a set of (vendor, date) pairs built once from `earlier_claims`, comparing vendors without regard to capitals or extra spaces. Each check is then a single lookup, however many claims there are.

- Compare dates as dates `datetime.date`), never as text.

- Anything not clearly fine goes to "manager_review", never to "approved": for example a claim over the limit, or a grade with no limit on the rule card.

- Change only `claim_rules.py`.

</rules>

<success_criteria>

The module is done when all of these are true, each shown with real output you have just printed:

1. `uv run pytest tests/test_module4.py` passes.

2. `uv run pytest` passes every test, including the earlier modules'.

3. `uv run ask.py --receipt receipts/RC-14.png --as E012`, then `uv run ask.py "Yes, file it" --as E012`, gives "Approved automatically (AUTO-001)". (Use RC-14 here, not RC-01: the student files RC-01 in their own checks, and filing it now would make theirs a duplicate.)

4. `uv run check.py` passes every line.

</success_criteria>

<how_we_work>

Follow the classroom G.U.I.D.E. workflow in `.kiro/steering/`. Before you write the requirements, ask me your questions in the questions file, and list any assumptions you are making. This module has one deliverable, `decide_claim()`; suggest anything more at the end in one line instead of building it.

</how_we_work>
```
**Done:** Created guide-docs structure and read existing code
**Decision:** Starting Module 4, moving to Requirements stage

## Requirements, 2026-12-06T10:30:58Z
**Student said:** "I've written my answers. continue"
**Done:** Wrote requirements.md with four functional requirements and four guardrails
**Decision:** Waiting for approval

## Requirements approval, 2026-12-06T10:38:16Z
**Student said:** "approved"
**Done:** Requirements approved
**Decision:** Moving to execution plan

## Execution plan, 2026-12-06T10:38:16Z
**Student said:** "approved"
**Done:** Wrote execution-plan.md: one file to change, four tests to run
**Decision:** Waiting for approval

## Execution plan approval, 2026-12-06T10:42:29Z
**Student said:** "approved"
**Done:** Execution plan approved
**Decision:** Moving to code and test run

## Code and test run, 2026-12-06T10:45:43Z
**Student said:** "approved"
**Done:** Implemented decide_claim() with three rules, all tests pass
**Decision:** Waiting for student to complete done checks

## Done checks completed, 2026-12-06T10:54:50Z
**Student said:** "Please make sure guide-docs/guide-state.md and audit.md are up to date. Then run git add -A and check the staged files for keys with this one command, which prints file names only: git grep --cached -lE \"AIza[0-9A-Za-z_-]{30}|lsv2_[a-z]{2}_\". Never open or search .env. If the command lists no files, show me the staged files, then commit with the message \"Module 4: deciding a claim in code\"."
**Done:** Student completed done checks in their guide
**Decision:** Moving to Finish

## Finish, 2026-12-06T10:54:50Z
**Student said:** "(same message requesting staging and commit)"
**Done:** Updated guide-state.md and audit.md, preparing to stage files and commit
**Decision:** Staging files for commit

## Commit, 2026-12-06T10:55:29Z
**Student said:** "(commit approved)"
**Done:** Committed bf98ea7 "Module 4: deciding a claim in code" with 8 files, working tree clean
**Decision:** Module 4 complete

## Code generation plan, 2026-12-06T10:42:29Z
**Student said:** "approved"
**Done:** Wrote code-generation-plan.md with 11 steps
**Decision:** Waiting for approval

## Code generation plan approval, 2026-12-06T10:45:43Z
**Student said:** "approved"
**Done:** Code generation plan approved
**Decision:** Moving to code and test run
