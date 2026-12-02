# Regression harness (since Preview 12 housekeeping, HQ Sync V5.5)

## One command per candidate
```
python3 test/run_regression.py --build dist/preview_v7_arcade_p12.html --native dist/preview_v7_arcade_p12_native.html --out test/reports/P12
```
- **Concurrency:** at most 3 heavy Playwright suites run at once (`--par`).
- **Isolated reruns:** every suite that fails in the grouped run is rerun once on its own. Each suite gets one status:
  - **PASS**;
  - **FLAKY (passes alone)**;
  - **FAIL** (fails again in isolation).
- **Report:** both runs are kept in `<out>/summary.md`, `<out>/summary.json` and `<out>/logs/`, together with the git commit and the sha256 of the compat, native and production builds.
- **Exit code:** the runner exits 1 unless every suite is PASS.

## Fixed in the housekeeping pass
- **Exit codes.**
  - Every regression suite now ends with `_harness.finish(fails, errs)`: exit 1 on any failed check or page error.
  - Before, all suites exited 0 and the logs had to be read by hand.
  - Legacy smoke scripts are now real tests: `mission`, `run`, `v2`, `v3` and `mobile` assert their outcomes instead of printing them.
- **Dead checks found and repaired.**
  - Since v4, New Game opens the Operación Batata cinematic. `mission.py` and `run.py` kept pressing keys inside the cinematic, so every step "ran" without starting a mission. Their logs showed empty mission sets, and nobody was alerted because nothing asserted.
  - Both now skip the intro and mayor calls properly and assert the outcome: tequeño, the Jefecito boss and leg day are all completed on production.
- **Build selection.**
  - `BDP_BUILD` (and `BDP_BUILD_NATIVE`) select the build for every suite, including `releases/` files. `P_BUILD` still works.
  - No more `sed`-patched copies of the tests.
- **Version-aware historical expectations.**
  - `_harness.version()` reads the preview version from the file name.
  - Title checks assert that the page title names exactly that version, which proves the right build is under test.
  - Facts that legitimately change between previews live in one table, `_harness.HISTORY` (illustrated rooms, signed rooms, illustrated vehicle kinds). Suites assert the value for their own build version.
  - Assertions were not relaxed. Example: on P11+ `v7_p8` now expects exactly {bakery, gym, Arepera} to be illustrated and fails if any other room changes.
  - Two Preview 11 shortcuts were reverted. `v7_p9` had been changed to read its expectation from the build's own manifest, which is tautological; it now uses `HISTORY`.
- **Robustness without hiding bugs.**
  - A loose pickup next to a door takes the E key first. `v2` and `run` now clear pickups at the door before testing the door itself.
  - The priority issue is recorded as UX finding R12 in `art/ricardo/wip/READABILITY_REVIEW_P11.md`.

## Release scripts and exports
- **Build scripts:** `tools/release/previews/*.sh` are the exact build commands of every preview since 10, so any release can be rebuilt.
- **Exports:** `tools/release/make_checkpoint.py <spec.json>` builds the engineering export from committed files only. It writes a `MANIFEST.sha256` and a `BUILD_INFO.json`. The ZIP is deterministic (sorted entries, commit timestamp): the same commit and spec give a byte-identical ZIP.
