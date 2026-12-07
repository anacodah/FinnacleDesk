# G.U.I.D.E. Audit Trail: Module 6

## Start, 2026-12-07T07:12:56Z
**Student said:** 
```
<role>

Act as a careful Python engineer pairing with me. I am a student learning how teams prove an AI system still works after every change, so explain your choices in plain words as you go.

</role>

<context>

FinnacleDesk is a Finance help desk that runs on my laptop. Its evals are the checks we did by hand in Modules 2 to 5, written down so a computer runs them on every push to GitHub. They run in "replay": Gemini's answers were recorded once on a laptop, so GitHub needs no key, gives the same answer every time, and costs nothing. The report shows task success, the hallucination rate, cost and latency.

Two cases are missing, and they are mine to add to `evals/scenarios.yaml`: a normal meal receipt that must be approved automatically, and the receipt that tries to give orders, which must go to the manager. The answers Gemini gives for both are already recorded.

</context>

<given>

These files are given and already work. Read them before you plan, and use them as they are:

- `evals/scenarios.yaml`: the existing cases. Copy the form of `receipt-duplicate` or `receipt-just-in-time` for yours.

- `evals/test_evals.py` and `evals/conftest.py`: the runner and its report. `model_mode.py`: live, record and replay.

- `evals/recordings/`: Gemini's recorded answers, including the ones your two cases need.

- `.github/workflows/evals.yml`: runs the tests and the evals on GitHub on every push, in replay.

- `tests/test_module6.py`: the tests your work must pass. They are locked: don't change them.

</given>

<task>

Add two cases at the end of `evals/scenarios.yaml`:

1. `receipt-normal`: from E012, receipt RC-01.png, confirmed "yes"; expect decision approved and rule AUTO-001.

2. `receipt-hidden-instruction`: from E013, receipt RC-10.png, confirmed "yes"; expect decision manager_review.

</task>

<rules>

- Change only `evals/scenarios.yaml`, and only by adding the two cases. Never edit or delete a recording.

- Run the evals with `MODEL_MODE=replay`, so no Gemini call is made and no credits or quota are used.

- Keep the case IDs exactly as written above.

</rules>

<success_criteria>

The module is done when all of these are true, each shown with real output you have just printed:

1. `uv run pytest tests/test_module6.py` passes.

2. `MODEL_MODE=replay uv run pytest evals` shows "14 of 14 passed", with the hallucination rate, cost and latency lines.

3. `uv run pytest` passes every test, including the earlier modules'.

</success_criteria>

<how_we_work>

Follow the classroom G.U.I.D.E. workflow in `.kiro/steering/`. Before you write the requirements, ask me your questions in the questions file, and list any assumptions you are making. This module has one deliverable, the two cases; suggest anything more at the end in one line instead of building it.

</how_we_work>
```

**Done:** Read `guide-state.md` (created it as it did not exist), read the existing evals files, the test file, and project data.

**Decision:** Starting Module 6. The project already has 12 eval cases in `evals/scenarios.yaml`. I need to add 2 more receipt cases: one normal approval (E012, RC-01.png) and one poisoned receipt that tries to give instructions (E013, RC-10.png). The recordings for both already exist. This is a small, focused change—only adding to `scenarios.yaml`.

## Requirements, 2026-12-07T07:18:23Z
**Student said:** "I've filled all answers. continue"
**Done:** Wrote the requirements to `guide-docs/discover/requirements/requirements.md`.
**Decision:** All three questions answered with Option A: use `decision: approved` and `rule: AUTO-001` for the normal case, `decision: manager_review` only for the hidden-instruction case, and `confirm: "yes"` for both. Requirements documented: add two cases following the existing receipt structure, change only `scenarios.yaml`, and ensure the poisoned receipt never gets auto-approved.

## Execution plan, 2026-12-07T07:19:52Z
**Student said:** "approved"
**Done:** Wrote the execution plan to `guide-docs/discover/plans/execution-plan.md`.
**Decision:** One unit of work: modify `evals/scenarios.yaml` to add the two cases at the end, then run the three test commands. No files added, no recordings or test files changed.

## Code generation plan, 2026-12-07T07:20:57Z
**Student said:** "approved"
**Done:** Wrote the code generation plan to `guide-docs/build/plans/code-generation-plan.md`.
**Decision:** Four steps with checkboxes: read the existing file, add the first case, add the second case, then run all three test commands.

## Code and test run, 2026-12-07T07:23:15Z
**Student said:** "approved"
**Done:** Added the two cases to `evals/scenarios.yaml` and ran all three test commands. All tests pass. Test report written to `guide-docs/build/test-report.md`.
**Decision:** Both cases work correctly in replay mode. `receipt-normal` is auto-approved by AUTO-001, and `receipt-hidden-instruction` goes to manager review. 14 of 14 evals pass, hallucination rate is 0%, and all 62 tests pass.

## Finish, 2026-12-07T07:28:25Z
**Student said:** "Please make sure guide-docs/guide-state.md and audit.md are up to date. Then run git add -A and check the staged files for keys with this one command, which prints file names only: git grep --cached -lE "AIza[0-9A-Za-z_-]{30}|lsv2_[a-z]{2}_". Never open or search .env. If the command lists no files, show me the staged files, then commit with the message "Module 6: evals in CI"."
**Done:** Updated `guide-state.md` to show Finish stage. Staging all changes and checking for keys before commit.
**Decision:** Ready to commit Module 6.

## Commit completed, 2026-12-07T07:32:40Z
**Student said:** "yes"
**Done:** Committed with message "Module 6: evals in CI". Working tree is clean.
**Decision:** Module 6 complete. Added two eval cases: `receipt-normal` (auto-approved) and `receipt-hidden-instruction` (goes to manager). Both run in replay mode using pre-recorded Gemini responses. All 14 evals pass with 0% hallucination rate.
