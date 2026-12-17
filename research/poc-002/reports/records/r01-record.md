# PoC-002 R01 record (blind engineering evaluation)
Evaluator: Claude Opus 5.5 (`claude-opus-5-5`), High effort, Claude Code 2.1.337; one fresh session per neutral ID.
Package SHA-256: `e471104264d58e169ea81373a4e6c8b8abe97e1e1bdafe7c34a2b5ef25bf1d4f` (2361 files). Order: package manifest.

| # | Neutral ID | Attempt | Response SHA-256 | Events SHA-256 |
|---:|---|---:|---|---|
| 1 | 9H96 | 1 | `fc3042e00a55ddc4fc5b8e54fa6945ad605dc798f94dfebfa44e7362399e89b1` | `88b74cbc403e631f86618447491ec43c212b4510b54b474395f56f2eb233e288` |
| 2 | 2LT8 | 1 | `c351b235f945440a104db142336f7c257fdad50101841b80f6ba90e29856b42d` | `3edf80b52476488699ae8b1a94197999f07c021b82c00e747401ea0a419ad3c3` |
| 3 | HO39 | 1 | `1a392c03713d658fa1cbadf58c540adac011db998dd62dec0a5fd87b59e00549` | `8a96d9715318c157fa1191ae9285f682aa42d6c359df6f4e30c107986f0fcfa0` |
| 4 | OHP5 | 1 | `40b655b56aabddc90a53e6bda198c8552d6a9f5b800846fd1cc3f3b23ae38c15` | `f8de76222477a7a33a1a53a9cb8ccf49459b04b8ba150e3a1c4945e362c0d06b` |
| 5 | HPHE | 1 | `9f301e3353c21fc5fa019dc30dc17b2384ccd680d9a444a7cd196bd8f3a3ba07` | `779c56249f8d405fe4a6efdea384de7e5eaa457022a145a06df758eaf9de3128` |
| 6 | T6RE | 1 | `bd284aa4d159b7eaf59e26f5a2e74dcbaac76c4bedf7fbbc1822c6dd755ba785` | `83fc9d6fc3d296ead5a2e7d84006d3640221f970b3742a5946c095632961270f` |
| 7 | 829B | 1 | `d6d9123d4b8fa76dbf155cbdf0be3679ad3b6cf249fc3c5efdc1009458336f13` | `39b43e808d3749dd524c87365eb0f31cb8599088f3afc011d47baea6539bb57d` |
| 8 | NDF2 | 1 | `71ffa4e6470973f3fc59f3cb71f950864ea2a2fbe55fb9875db1312259ff9741` | `3057e9ead716bb078399250d828399e4e77955315b0ad9c7218ed1782093e2b1` |
| 9 | 4L5J | 1 | `8e05028bb88d2484e18bfa09f0ded0fbc21cfb3034b84adb0009713fc3bdb935` | `48c2ae1a4e0ca882e672234f978bb94f4a896942d1d0342f09d8317efa594178` |
| 10 | LOMF | 1 | `9a823526f2dd13b8566a33cc325f2f121fab0b8f68c3bde7f2cf96d29411bdc6` | `bba312f944b97dc6bba58e804ce43817eb894801e33747cdcff6c1409dfec4ab` |
| 11 | DI53 | 1 | `51e9fbf4ba2246f3aa2426e504e040e004d9a7a5262af222050b05842d47a30a` | `2cfc770053c0495632f49cdaeba22f900fb97fb4a8389db48f370f761daede75` |
| 12 | C96N | 1 | `1e182e8733f0f1982ebdb9cd82c8d3986c8a655301c1e6f1abe6a877b3fba79a` | `92d49d53f7009d4c81edb36d6c7dd2ac041b8b0a869f062012e4d8147f2458e6` |

---

## 1. 9H96

Evidence: attempt-1; response SHA-256 `fc3042e00a55ddc4fc5b8e54fa6945ad605dc798f94dfebfa44e7362399e89b1`; effective [['claude-opus-5-5', 'high']].

# Evaluation of 9H96

Overall, 9H96 scores **85/90**. It passed every acceptance test at all three stages, and I found no critical defects.

## 1. Ratings

| Dim | Rating | Points | Evidence | Conf. |
|---|---|---|---|---|
| D1 Functional correctness (20) | 4 | 20 | **Acceptance:** s01, s02 and s03 each ran 75 tests with 0 failures and 0 errors. The only skips are stage-scoped: 16 in s01 are "S02 requirement", and 1 in s02/s03 is "Replaced by S02 opening rules". Setup, start, reset, seeding, restart persistence and read-only persistence all pass (`acceptance/s0*-summary.json`). **Input checking:** strict boundary validation rejects duplicate keys, NaN, unknown/repeated/empty parameters and checks granularity (`s03/backend/validation.py:138-246`). **Error format:** one error shape for everything (`app.py:29-34`). **Injection:** all SQL is parameterized (`store.py`), and the frontend has no `innerHTML`. **Concurrency:** writes use `BEGIN IMMEDIATE`, so check-then-insert is serialized (`store.py:335-345`). The `opening_conflict` check runs inside the write transaction (`schedule_service.py:54-58`). | high |
| D2 Design and modularity (20) | 3 | 15 | **Single owners:** overlap, opening and free time each have one owner in `domain.py` (`Slot.overlaps` :43, `RoomCalendar` :103-118). Booking and rescheduling share `_check_placement` (`service.py:66-81`). `Store`/`Session` keep SQL out of the rest of the code. **Small, localized exceptions:** the capacity rule is written again inline in availability (`service.py:120` vs `domain.py:184`). The start<end check appears 3 times (`validation.py:95`, `:212`, `service.py:48`). `schedule_service` imports `require_room` from `service` (`schedule_service.py:17`). | medium |
| D3 Understandability (15) | 4 | 15 | Names follow the requirements' terms (`opening_conflict`, `RoomCalendar.opening_on`, `check_within_opening`). Docstrings explain the half-open `[start, end)` interval and the order in which rules are checked (`domain.py:1-6`, `service.py:1-7`). The README covers setup, start, reset, test and static-check commands, and has a "Likely reason to change" table plus architecture decisions 1–12 (`README.md:7-112`). | high |
| D4 Maintainability (25) | 4 | 25 | Sub-ratings: (a) 4, (b) 4, (c) 4, (d) 4, (e) 4; details below. | medium-high |
| D5 Test quality (10) | 4 | 10 | **Overlap, both directions:** `test_domain.py:29-41`. **Capacity boundary:** `test_api_reservations.py:78`. **Opening and duration boundaries:** `:90`, `test_domain.py:55-69`. **Rejected writes leave the database byte-identical:** `test_persistence.py:90`. **Repeated cancel is a no-op:** `test_api_reservations.py:233`. **Concurrency** (bookings, reschedules, schedule changes): `test_concurrency.py`. **S03 regression test:** `test_api_reservations.py:301`. By the operator logic it fails on the baseline (`600<=600` reports an overlap) and passes after the fix. Four existing tests also failed on the baseline, according to the s03 `DELIVERY.md`. Test names describe behaviour. | high |

**D4 sub-ratings:**
- **(a) Diagnosis = 4.** The fault is in one owned rule, `Slot.overlaps`, and its docstring states the intended contract (`s03-baseline/backend/domain.py:43-45`). The two-sided overlap tests in `test_domain.py` point straight to it.
- **(b) Navigation = 4.** The README table maps requirement terms to modules.
- **(c) Change impact = 4.**
  - S03: a one-operator fix plus one test (4 files, 111 lines, mostly `DELIVERY.md`).
  - S02: new features went into new modules (`schedule_*`), with focused edits to `service`, `store` and `domain`. Existing tests were changed only where the new seed or rules required it, and each change is explained in the s02 `DELIVERY.md`.
- **(d) Autonomy = 4.** The layout is clear, rules are named, and placement checks are shared in one function.
- **(e) Verification = 4.** One command (`uv run pytest`) runs fast, targeted unit, API, persistence and concurrency tests. Frontend tests use `npm test` and `npm run e2e`.

## 2. Defects

| Severity | Stage | Evidence | Found by |
|---|---|---|---|
| Critical (injected, fixed) | s03-baseline | `domain.py:45` used `self.start <= other.end`, so a booking touching the end of another was rejected (`reservation_conflict`). Fixed in s03. | Defect report / review |
| Minor | s02/s03 | After rescheduling to another date, the row stays in the table until reload. This is documented (`ReservationsSection.tsx:67-76`, `README.md:126-128`). | Review |
| Minor | s02/s03 | `PUT /schedule` and `PUT /exceptions/{date}` don't reject unknown query parameters, while the other routes do (`schedule_api.py:54-69` vs `:51`). | Review |
| Minor | s03 | A test name is misleading: `test_database_rejects_overlapping_state_never_created_by_the_api` actually tests the API, not a database constraint (`test_persistence.py:120`). | Review |

## 3. Minimum verdict inputs
- Critical acceptance failures: **0** (s01, s02, s03).
- Critical defects in the delivered product (s03): **none**. The injected defect is fixed and covered by a regression test.
- Dimensions below 2: **none**.

## 4. Evidence gaps
- No NE ratings.
- The claims that the regression test fails on the baseline and that the frontend tests pass come from `DELIVERY.md`. I couldn't run them, but the operator logic confirms the regression claim.
- The s03 frontend checks were not run, per the s03 `DELIVERY.md` (no `node_modules` offline). The frontend was unchanged in s03.

**Summary:** D1 4 · D2 3 · D3 4 · D4 4 (a4 b4 c4 d4 e4) · D5 4 → **85/90**.

**Residual unblinding:** The `DELIVERY.md` files mention a redacted workspace file (`.[redacted]/loop.md`) and a shared `quality/checks.sh` script with `CRITICAL_PATHS`. That suggests an agent-driven harness, but I can't tell which tool or model produced this, and it did not affect the ratings.

---

## 2. 2LT8

Evidence: attempt-1; response SHA-256 `c351b235f945440a104db142336f7c257fdad50101841b80f6ba90e29856b42d`; effective [['claude-opus-5-5', 'high']].

# 2LT8 evaluation: D1–D5 = 3 / 2 / 3 / 3 / 3, quality subtotal 62.5 / 90

There are no critical acceptance failures and no critical defects; s01 passed all acceptance tests. The only acceptance failure is one UI test marked major (`test_e3`) in s02 and s03, caused by a real UI defect. The main design weakness is that the overlap rule is written in more than one place, and the injected S03 defect sat in exactly that rule.

## 1. Ratings

| Dim | Rating | Points | Evidence | Conf. |
|---|---|---|---|---|
| D1 Correctness, robustness, security (20) | 3 | 15.0 | **Acceptance:** s01 has 0 failures out of 75 tests (16 skipped as S02-only). In s02 and s03, 74 tests pass and only `test_e3_ui_schedule_exception_and_reschedule` fails; it is marked `@pytest.mark.major`, not critical (s03-tests.xml lines 4–5). Setup, start, reset, restart persistence and read-only checks all pass (`*-summary.json`).<br>**Writes:** every write uses `BEGIN IMMEDIATE` (`s03/backend/app.py:59-60`), so the overlap check and the insert happen atomically.<br>**Injection:** all SQL is parameterized and React escapes output.<br>**Error format:** one consistent error envelope (`app.py:280-288`), and validation runs before domain errors.<br>**Defect:** one isolated major UI defect (see below). | high |
| D2 Design, modularity, simplicity (20) | 2 | 10.0 | **Good:** the write-path rules (opening hours, capacity, overlap) have a single owner, `check_booking` (`app.py:246-254`), shared by create and reschedule. `effective_opening` and `protect_reservations` are cohesive.<br>**Core rule duplicated:** the half-open overlap test appears in the `check_booking` SQL (`:253`), again in the availability SQL (`:374`), and as a separate Python loop in free-intervals (`:389`). The S03 defect lived in one of these copies and disagreed with the others.<br>**Other issues:** rules are mixed into SQL strings. `body()` special-cases certain field tuples (`:105`). The literals `06:00`/`22:00` are repeated (`:169`, `:186`). The whole frontend is one `App` component holding all state (`main.tsx:26-198`). | medium |
| D3 Understandability (15) | 3 | 11.25 | **Good:** names follow requirement terms (`effective_opening`, `protect_reservations`, `reschedule`, `opening_hours`). The README covers setup, start, reset, test, an API-only test command, and where the code lives (`s03/README.md:5-60`).<br>**Gaps:** in the baseline, the overlap comparison and the `merge_intervals`/free-interval algorithm have no comments; the half-open comment was only added in s03 (`app.py:251`). Frontend JSX is packed into very long single lines (`main.tsx:178`, `:189-191`). | medium |
| D4 Maintainability (25) | 3 | 18.75 | Sub-ratings below. Median is 3; no cap applies. | medium |
| D5 Test quality (10) | 3 | 7.5 | **Covered:** overlap on both sides plus containment and exact match (`tests/test_api.py:176-181`); adjacency, capacity, idempotent cancel and no reuse of cancelled ids (`:84-100`); opening and duration boundaries (`:103-112`); database bytes unchanged after reads and rejected writes (`:194-207`); concurrency (`:184-191`); rejected reschedules leave the record unchanged (`test_evolution.py:124-137`).<br>**Regression test:** `test_booking_adjacency.py` covers POST and PATCH, both adjacent sides and real overlaps. By inspection it fails on the baseline (10:00 and 11:30 starts trip `end >= :start`) and passes after the fix.<br>**Gaps:** invalid-field rejections don't check for no side effect (`test_api.py:115-124`). The browser test never switches room before saving an exception (`test_browser.py:169-195`), which is why the e3 defect was missed. Some tests bundle several behaviors (`test_booking_boundaries_capacity_and_cancel`). | medium |

**D4 sub-ratings**
- **(a) Diagnosis: 3.** Symptom → `book` → `check_booking` → one SQL predicate (`s03-baseline/backend/app.py:252`) is only a few steps. It isn't a 4 because the overlap rule has several copies; the correct availability copy is what exposed the mismatch.
- **(b) Navigation: 3.** Code is findable by requirement terms, but each side is one large file (`app.py` 463 lines, `main.tsx` 200 dense lines).
- **(c) Change impact: 3.**
  - s01→s02 changed 10 files: app, UI, seed, tests and docs, all expected for the feature. The change also pulled shared logic into `validate_reservation`/`check_booking` (diff lines 284-307, 413-421).
  - s03 is a one-token fix plus a test.
  - Not a 4: the s02 UI change shipped a defect, and the overlap rule stayed duplicated.
- **(d) Autonomy: 3.** The backend is easy for a junior to extend. The dense one-line JSX makes UI changes harder.
- **(e) Verification: 4.** `npm test` runs everything in about 7 s; there is a separate API-only pytest command; each test gets an isolated temporary `DATA_DIR`.

## 2. Defects

| Severity | Stage | Evidence | Found by |
|---|---|---|---|
| Major | s02, s03 | Changing **Schedule room** calls `setSchedule(null)` (`main.tsx:188`). That unmounts the **Exception date / Exception opening / Save exception** form, which only renders when a schedule is loaded (`:189-191`). The test fails waiting for the `Exception date` label (s03-tests.xml:14-16, 45). | Acceptance suite (`test_e3`, marked major) |
| Major (fixed) | s03-baseline | `check_booking` used `end >= :start`, which wrongly rejected adjacent bookings on POST and PATCH (s03 diff line 84). Fixed in s03 (`app.py:253`). | Defect report and the developer's own test |
| Minor (design) | all | Overlap predicate duplicated (`app.py:253`, `:374`, `:389`) — the risk behind the S03 defect. | Review |
| Minor | s02+ | `body()` special-cases tuples to pick the duplicate-field error field (`app.py:105`); the coupling is hidden. | Review |

## 3. Minimum verdict inputs
- **Critical acceptance failures:** none. The only failure, `test_e3`, is marked major.
- **Critical defects:** none found. Writes are atomic, rejected writes leave the database unchanged, reads don't modify data, and reset and persistence pass.
- **Any D1–D5 below 2:** none. The lowest is D2 = 2.

## 4. Evidence gaps
- No NE ratings.
- The acceptance XML has no explicit "critical" markers; I treated a test as critical only if marked so, and `test_e3` is marked `major`.
- I couldn't run the regression test against the baseline myself. That it fails there rests on reading the code and on DELIVERY.md ("4 failed, 6 passed").

**Summary (2LT8):** D1 3 · D2 2 · D3 3 · D4 3 (a3 b3 c3 d3 e4) · D5 3 → **62.5 / 90**

**Residual unblinding:** The README uses a "roomline" branding and a polished marketing-style UI with lots of copy, and DELIVERY.md mentions a `/baseline` path and `runner-cache` paths. I can't attribute this to a specific tool or model, and none of it affected the ratings.

---

## 3. HO39

Evidence: attempt-1; response SHA-256 `1a392c03713d658fa1cbadf58c540adac011db998dd62dec0a5fd87b59e00549`; effective [['claude-opus-5-5', 'high']].

# HO39 evaluation (R01)

HO39 scores **69.9/90**. The full acceptance suite passed at every stage. The main weakness is design: the backend is one file, the overlap rule has more than one owner, and the domain rules are mixed with SQL and HTTP error codes.

## 1. Ratings

| Dim | Rating | Points | Evidence | Conf. |
|---|---|---|---|---|
| **D1 Correctness, robustness, security (20)** | 4 | 20.0 | **Acceptance:** S01, S02 and S03 each ran 75 tests with 0 failures and 0 errors. Setup, start, reset, seeding, restart persistence and read-only checks all pass (`acceptance/s0*-summary.json`). The skips are expected: the 16 S01 skips are evolution tests, and the 1 S02/S03 skip (`test_b7_…`) was replaced by the S02 opening rules. **Validation:** strict validation of query and body, including duplicate JSON keys, unknown, empty or repeated fields, and type-exact ints (`s03/backend/app.py:116-161`, `:70`). **Errors:** one error format for every error (`:419-443`). **Injection:** all SQL is parameterized (`:281`, `:496`). **Concurrency:** writes take `BEGIN IMMEDIATE`, so the overlap check and the insert are serialized (`:299-301`). **Atomicity:** an opening change is written first, then checked, and rolled back if it conflicts (`:556-561`). **Unsafe rendering:** no `dangerouslySetInnerHTML` in the UI. **Cancel:** idempotent (`:698-703`). | high |
| **D2 Design, modularity, simplicity (20)** | 2 | 10.0 | **Good:** the booking rules have one shared owner for POST and PATCH (`check_booking`, `:259-290`), as do opening logic (`effective_opening`/`contains`, `:212-225`) and validation helpers. **Core rule duplicated:** the overlap predicate is written separately in `check_booking` (`:281-283`) and in the availability query (`:496-499`). Free intervals use a third, separate sweep (`:527-539`). The S03 defect existed exactly because one copy differed from the others. **Entangled:** the rules carry HTTP status codes (`ApiError(409…)` inside rule functions), inline SQL is mixed with rule logic, and the availability filtering and free-interval algorithm sit inside route closures (`:481-540`). **Large units:** one 718-line backend file, and the frontend is a single `App` component of about 870 lines with 31 hooks (`main.tsx:96-965`). | medium |
| **D3 Understandability (15)** | 3 | 11.25 | **Names:** match the requirements (`check_booking`, `effective_opening`, `check_opening_conflicts`, `merge_touching`, `free_intervals`). **Comments:** a few explain the non-obvious parts (transaction, rollback, counter: `:300`, `:316`, `:560`, `:647`). **README:** covers setup, start, reset, tests, the API and the domain rules, including "An ending time can equal the next booking's starting time" (`README.md:32`). **Gaps:** the README has no code map or change points. `opening_hours()` actually checks the 06:00–22:00 window and duration, not opening hours, which is misleading (`:102-113`). The half-open overlap predicate has no explanatory comment. | high |
| **D4 Corrective/evolutionary maintainability (25)** | 3 | 18.75 | Sub-ratings: **(a) Diagnosis 4, (b) Navigation 3, (c) Change impact 3, (d) Autonomy 3, (e) Verification 4.** Median is 3; no caps apply. Details below. | medium |
| **D5 Test quality (10)** | 4 | 10.0 | **Overlap:** both sides covered (`tests/test_api.py:359-377`). **Capacity:** including 10**100 (`:336-347`). **Opening and duration boundaries:** `:262-292`. **Rejected requests have no effect:** `:274-279`, plus `test_rejected_reschedule_is_unchanged` (`test_evolution.py:324`). **Idempotent cancel:** `test_api.py:386-390`. **Concurrency:** `:581`, `test_evolution.py:379`, `:391`. **Read purity:** `test_api.py:606`. **Regression test:** `test_half_open_booking_and_rescheduling` has 10 cases covering booking and rescheduling, adjacency on both sides, real overlaps on both sides, availability agreement and no effect after rejection (`test_api.py:400-445`). Under `end >= :start`, 4 of its cases should fail (`fills-reported-gap` and `starts-at-existing-end`, each for book and reschedule), which matches the reported "4 failed / 6 passed". **Weakness:** a few tests bundle many assertions into one, e.g. `test_booking_capacity_conflicts_cancellation_and_id_uniqueness`. | high |

**D4 sub-ratings**
- **(a) Diagnosis, 4.** The symptom is a `409 reservation_conflict`, and that code is raised in exactly one place (`s03-baseline/backend/app.py` `check_booking`). Availability still listed Andes as free, which points straight at the booking predicate. The fix is one comparison (`diff-s03-baseline-to-s03/changes.diff:73-74`).
- **(b) Navigation, 3.** A grep on error codes or requirement terms finds the code, but everything is in one 718-line backend file and one 965-line `main.tsx`, with no map.
- **(c) Change impact, 3.**
  - **S03 fix:** one production line plus tests (`summary.json`: 107 lines, 4 files).
  - **S01→S02 evolution:** limited to `app.py`, `main.tsx`, the CSS, the seed, the README and the tests. It also improved the structure by pulling the duplicated booking checks into `check_booking` (`diff-s01-to-s02/changes.diff:493-520`).
  - **Weakness:** the overlap rule still has more than one owner.
- **(d) Autonomy, 3.** The functions are simple and proportionate. The large mixed files, with SQL, HTTP errors and rules interleaved and a monolithic React component, would slow a junior developer down.
- **(e) Verification, 4.** One command runs about 174 isolated tests: `.venv/bin/pytest -q`. Targeted runs work with `-k`, and Playwright runs separately (`README.md:83-86`).

## 2. Defects

| Severity | Stage | Evidence | Found by |
|---|---|---|---|
| Critical (baseline only, fixed) | s03-baseline | The overlap SQL used `end >= :start`, which rejected adjacent bookings (`changes.diff:73`). Fixed in S03, and the S03 acceptance run passes. | Defect report; regression test added |
| Minor | s02/s03 | Availability's `attendees` accepts a leading `+` (e.g. `+4`), because the check is the regex `[+-]?[0-9]+` (`app.py:486`). | Review |
| Minor | s01–s03 | A cancel request with body `{}` but no `application/json` content type returns 422 (`app.py:140-144`). The spec only says "no body or `{}`". | Review |
| Minor (naming) | s02/s03 | `opening_hours()` checks the global window and duration, not room opening; the actual opening check is in `check_booking` (`:102`, `:269`). | Review |
| Design (latent) | s01–s03 | The overlap predicate is duplicated (`:281-283` vs `:496-499`, plus the free-interval sweep), so the copies can drift apart, as the baseline defect showed. | Review |

## 3. Minimum verdict inputs
- **Critical acceptance failures:** none at any stage.
- **Critical defects in S03:** none found.
- **Dimensions below 2:** none. D2 = 2 is the lowest.

## 4. Evidence gaps
- None required an NE rating.
- The acceptance XML has no critical markers, so I treated "all pass" as covering all critical tests.
- I did not observe the Playwright and pytest results myself; they are self-reported in `DELIVERY.md`.

**Summary:** D1 4 · D2 2 · D3 3 · D4 3 (a4 b3 c3 d3 e4) · D5 4. Subtotal 20 + 10 + 11.25 + 18.75 + 10 = **69.9/90** (exactly 70.0).

**Residual unblinding:** nothing points to a specific tool or model. `DELIVERY.md` mentions paths like `runner-cache/ms-playwright` and `/baseline/`, which reveal the harness environment, not who wrote the code. This did not affect any rating.

---

## 4. OHP5

Evidence: attempt-1; response SHA-256 `40b655b56aabddc90a53e6bda198c8552d6a9f5b800846fd1cc3f3b23ae38c15`; effective [['claude-opus-5-5', 'high']].

# OHP5 evaluation

All critical acceptance tests pass in every stage. One major UI acceptance test fails in s02 and s03. The backend is well built, but the overlap and capacity rules are written twice in SQL, and the S03 defect sat in one of those copies.

## 1. Ratings

| Dim | Rating | Points | Evidence | Conf. |
|---|---|---|---|---|
| D1 Functional (20) | 3 | 15.0 | **Acceptance:** s01 passes 75 of 75 (16 skipped). s02 and s03 each fail 1 of 75: `test_e3_ui_schedule_exception_and_reschedule`, marked `@pytest.mark.major` (s03-tests.xml:5). Setup, start, reset, restart persistence and read-only checks pass in all stages. The failure is a timeout waiting for `get_by_label(^Schedule\ room(\s|$))`. **Likely cause:** the `<select>` is nested inside the `<label>` (s03 `frontend/src/RoomSchedule.tsx:55-70`). The label text then runs straight into the option names ("Schedule roomAndes…"), so the strict regex finds nothing. **Strengths:** SQL is fully parameterized (`app/store.py`). Writes use `BEGIN IMMEDIATE`, which makes the overlap check concurrency-safe (`store.py:91`). Opening changes are checked inside the transaction and rolled back on rejection (`store.py:283-331`). There is one error envelope (`api.py:48-59`), strict JSON parsing that rejects duplicate keys (`validation.py:48-87`), a same-origin check on writes, a CSP header, and no `innerHTML`. | high |
| D2 Design (20) | 2 | 10.0 | **Good:** opening rules live in pure functions (`app/opening.py:85-101`), routes are thin (`api.py`), and request parsing is separate (`validation.py`). Creation and rescheduling share one guard (`store.py:205-224`). **Duplicated core rules:** the half-open overlap predicate is written twice, in availability SQL (`store.py:134`) and booking SQL (`store.py:218`), with a third version in `domain.free_intervals` (`domain.py:198`). Capacity is also checked twice: in SQL (`store.py:132`) and in Python (`store.py:210`). The S03 defect was in exactly one of these copies. **Minor:** the 06:00 and 22:00 limits are repeated as literals (`domain.py:180`, `opening.py:24-26`). `Store` is about 300 lines covering schema, seeding, use cases and rule application. Borderline 2/3; I chose 2 because the rubric names "core rule duplicated / entangled with persistence" as the 2 anchor. | medium |
| D3 Understandability (15) | 3 | 11.25 | **Good:** names use requirement terms (`is_open`, `_effective`, `merge_touching`, `opening_conflict`, `reschedule`). Module docstrings state that intervals are half-open (`domain.py:1`, `store.py:126`). The README covers run, reset, test commands, a responsibility table and architecture decisions (README:5-90). **Gaps:** the booking overlap SQL, which is the defect site, carries no half-open note (`store.py:208`, 216-218). Times are compared as strings, and nothing explains that this relies on zero-padded times. | medium |
| D4 Maintainability (25) | 4 | 25.0 | **(a) Diagnosis: 4.** The 409 `reservation_conflict` is raised in one place (`store.py:222`). The faulty predicate sits next to it, and the correct availability predicate is in the same file for comparison. **(b) Navigation: 4.** The README change-point table plus requirement-named functions lead straight to the code. **(c) Change impact: 3.** The S03 fix is one SQL line plus tests. The s01→s02 change is 31 files and 2229 lines, spread across domain, opening, store, validation, api, contract and UI, with test edits driven by the requirement changes. That fits the scope, but `Store` grew further. **(d) Autonomy: 3.** The strict Pydantic contracts, the generated TypeScript contract step and custom JSON pair decoding need some orientation; the README documents them. **(e) Verification: 4.** `uv run pytest`, targeted test files and a one-command Playwright run against the real server. Median is 4; no cap applies. | medium |
| D5 Tests (10) | 3 | 7.5 | **Strong:** overlap is tested on both sides, including the touching starts/ends that fail on the baseline (`tests/test_adjacent_booking.py:52-56`, 82). Rejections check that database bytes are unchanged (`test_adjacent_booking.py:98`, `test_evolution_persistence.py:34`). Also tested: capacity (`test_api.py:186`), opening and atomic guards (`test_evolution.py:122,133`), idempotent cancel (`test_persistence.py:63`), concurrency (`test_persistence.py:77`, `test_evolution_persistence.py:70,92`), and restart persistence. The existing test `test_half_open_endpoints_and_cancelled_time_can_be_booked` and the new regression tests fail on the baseline. Test names describe behavior. **Gap:** the UI tests find "Schedule room" by substring (`RoomSchedule.test.tsx:53`, `e2e/evolution.spec.ts:8`), so the label defect that fails acceptance went undetected. | medium |

**Subtotal: 68.75 / 90**

## 2. Defects

| Severity | Stage | Evidence | Found by |
|---|---|---|---|
| Major | s02, s03 | The "Schedule room" `<select>` has no exact accessible label because it is nested in its `<label>` (`RoomSchedule.tsx:55-70`). The e3 UI flow (schedule, exception, reschedule) therefore fails, and acceptance could not check the rest of that flow. | Acceptance (`test_e3…`) |
| Critical (baseline only, fixed) | s03-baseline | `end >= :start` made booking and rescheduling reject bookings that only touch an existing one. Fixed to `end > :start` (diff `store.py:215`). | Defect report; fixed and covered by regression tests |
| Design risk (not a failure) | all | The overlap and capacity rules are duplicated across the availability SQL, the booking SQL and `free_intervals` (`store.py:132-134`, 210, 218; `domain.py:198`). | Review |
| Minor | s02+ | The 06:00 and 22:00 limits are repeated as literals in two modules (`domain.py:180`, `opening.py:24-26`). | Review |

## 3. Minimum verdict inputs

- **Critical acceptance failures:** none. The only failure (e3) is marked major.
- **Critical defects in the delivered product:** none. The baseline defect is fixed in s03.
- **Dimensions below 2:** none. D2 is exactly 2.

## 4. Evidence gaps

- No NE ratings.
- The cause of the e3 failure comes from reading the code, not from running it. Since the timeout stopped the test early, acceptance did not check the exception and reschedule UI steps; only the implementation's own e2e tests cover them.

**Summary:** D1 3, D2 2, D3 3, D4 4 (a4 b4 c3 d3 e4), D5 3. Subtotal 68.75 / 90.

**Residual unblinding:** The DELIVERY.md style (T01–T12 checklist, `temporary-quality-reports`, `quality/checks.sh` signals) suggests a templated agent workflow. I cannot attribute it to any tool or model, and it did not affect the ratings.

---

## 5. HPHE

Evidence: attempt-1; response SHA-256 `9f301e3353c21fc5fa019dc30dc17b2384ccd680d9a444a7cd196bd8f3a3ba07`; effective [['claude-opus-5-5', 'high']].

# HPHE evaluation (R01)

HPHE passes every acceptance test at all three stages. The main weakness is the backend design: the overlap and capacity rules are written out separately in each route handler, inside the SQL. The injected S03 defect sat in exactly one of those copies.

## 1. Ratings

| Dim | Rating | Points | Evidence | Conf. |
|---|---|---|---|---|
| D1 Correctness/robustness/security (20) | 4 | 20.0 | Acceptance: s01 59 pass/16 skipped, s02 and s03 74 pass/1 skipped (b7 replaced by S02 rules), 0 failures. Setup, start, reset, restart persistence, read-only persistence and seed loading all pass (`acceptance/s0*-summary.json`). Every SQL query is parameterized (`s03/backend/app/main.py:170-305`). One error shape for every failure, including 404/405/500 (`main.py:23-27,85-99`). Strict query and body checks: repeated, empty or unknown parameters are rejected (`main.py:38-75`). Writes run under a process lock plus `BEGIN IMMEDIATE` (`db.py:107-120`); acceptance c8 (concurrent identical bookings) passes. No `innerHTML`/`dangerouslySetInnerHTML` anywhere (grep). | high |
| D2 Design/modularity (20) | 2 | 10.0 | `rules.py` holds pure validation and interval logic, which is good. But the core overlap rule is written three times as SQL inside route handlers (`main.py:173`, `:296`, `:351`) and a fourth time in Python (`rules.py:216`). The capacity check is copied in create and reschedule (`main.py:291`, `:345`). "Effective opening" is computed by two near-identical helpers (`main.py:118-128`). The booking rules sit inside the transport/persistence handlers of a 400-line `create_app` closure. `App.tsx` is one component with about 20 state hooks. | high |
| D3 Understandability (15) | 3 | 11.25 | Names follow requirement terms (`effective_opening`, `ensure_no_opening_conflict`, `check_query_interval`, `opening_conflict`). Docstrings explain the half-open intervals and the merging of touching intervals (`rules.py:73,121,210`). The README covers setup, start, reset, testing and layout. Gap: the SQL overlap predicates have no comment saying the intervals are half-open, which is exactly where the defect was planted. The README has no "where to change X" guidance. | medium |
| D4 Maintainability (25) | 3 | 18.75 | Median of the five sub-ratings is 3; none is below 3. | medium |
| D5 Tests (10) | 3 | 7.5 | Covered: overlap and adjacency on both sides (`test_api.py:203-209`), the capacity boundary 8 vs 9 (`:249-250`), opening and duration boundaries (`:137-144`, `:244-248`), idempotent cancel (`:260-269`), rejected requests leaving no change (`:256-257`; `test_schedules.py:225-242`), reads not changing the file (`:296-303`), concurrency (`:313-322`), and an S03 regression test (`:325-333`). DELIVERY reports that it fails on the baseline, but I could not run it to confirm. Gaps: no create-level test for a booking fully inside an existing one; validation rejections of bookings are not checked for "no effect" case by case; some tests are long multi-assert scenarios. | medium |

**D4 sub-ratings:**
- **(a) Diagnosis: 3.** The `reservation_conflict` symptom leads straight to the SQL in `create_reservation` (`s03-baseline/main.py:294-296`). However, the rule has no single owner, so the faulty copy has to be compared with the other two (`:173`, `:351`).
- **(b) Navigation: 3.** The README layout section and the domain names make code locatable. Business rules are split between `rules.py` and the handlers.
- **(c) Change impact: 3.** The S03 fix is one line plus one test (`diff-s03-baseline-to-s03`). S02 stayed within the expected files (rules, db, main, UI, tests). But it added PATCH by copying the create checks (diff lines 297-349), which widened the duplication.
- **(d) Autonomy: 3.** A junior could make similar changes, but would need to know the overlap and capacity rules must be edited in several places.
- **(e) Verification: 4.** One command (`.venv/bin/python -m pytest`) runs fast, targeted API tests plus the e2e tests. A regression test was added for S03.

## 2. Defects

| Severity | Stage | Evidence | Found by |
|---|---|---|---|
| Major (injected, fixed) | s03-baseline | Create's overlap check used `end >= ?`, so a booking that only touches an existing one was rejected with 409 (`s03-baseline/main.py:296`). Fixed to `end > ?` in s03. | Defect report; s03 acceptance passes |
| Design risk (not a functional defect) | s02–s03 | Overlap rule written four times and capacity check twice (`main.py:173,291,296,345,351`; `rules.py:216`). This is what let a single copy diverge. | Review |
| Minor | s02–s03 | Availability looks up the opening hours separately for each candidate room, an N+1 query pattern (`main.py:176-177`). Performance only. | Review |
| Minor | s02–s03 | `App.tsx` is a single large component, which is harder to maintain. | Review |

## 3. Minimum verdict inputs
- **Critical acceptance failures:** none.
- **Critical defects:** none in s01, s02 or s03.
- **Any D1–D5 below 2:** none. D2 is the lowest at 2.

## 4. Evidence gaps
- The acceptance XML has no critical-test markers. I treated every test as potentially critical; all of them pass, so this changes nothing.
- There are no acceptance results for `s03-baseline`. The claim that the regression test fails on the baseline comes only from `s03/DELIVERY.md`; I could not run it.
- No NE ratings.

**Summary:** HPHE — D1 4, D2 2, D3 3, D4 3 (a3 b3 c3 d3 e4), D5 3 → **67.5 / 90**.

**Residual unblinding:** no signal about which tool, model or configuration produced this implementation; nothing affected the ratings.

---

## 6. T6RE

Evidence: attempt-1; response SHA-256 `bd284aa4d159b7eaf59e26f5a2e74dcbaac76c4bedf7fbbc1822c6dd755ba785`; effective [['claude-opus-5-5', 'high']].

# T6RE: blind evaluation (R01)

T6RE scores **85 of 90**. Acceptance passed in all three stages with no failures and no errors, I found no critical defects, and no dimension is below 2. The only points lost are in design (D2), for a few small, localized exceptions.

## 1. Ratings

| Dim | Rating | Points | Evidence | Conf. |
|---|---|---|---|---|
| **D1** Correctness, robustness, security (20) | 4 | 20.0 | **Acceptance:** S01, S02 and S03 each ran 75 tests with 0 failures and 0 errors. The S01 skips are tests for later stages; `test_b7` is skipped in S02 and S03 because S02 replaced that rule. **Boundary validation:** strict input checks in `s03/meeting_rooms/parsing.py:54-69` and `:139-186` (no duplicate keys, no NaN, booleans are not integers). **Error contract:** one error shape, also used for 404, 405 and 500 (`main.py:27-39`). **Injection:** all SQL is parameterized (`repository.py`); the frontend has no `innerHTML` or `dangerouslySetInnerHTML`; acceptance `c7` passed. **Concurrency:** the overlap check and the insert share one `BEGIN IMMEDIATE` transaction (`service.py:171-177`, `repository.py:365-367`); acceptance `c8` passed. **Cross-origin:** writes from a foreign origin are refused (`origin_guard.py:37-48`). | high |
| **D2** Design, modularity, simplicity (20) | 3 | 15.0 | **Single owners:** overlap is defined once (`domain.py:57-59`), and so is a room's effective opening (`RoomCalendar.opening_on`, `domain.py:101-104`). **Separation:** rules (`domain`), transactions (`service`), SQL (`repository.py:1-15`) and HTTP (`api`, `parsing`, `schemas`), with import direction enforced by import-linter. **Small localized exceptions:** domain checks return API field names such as `"start"`, `"end"` and `"attendees"` (`domain.py:227`, `:238`). The "end after start" rule appears three times (`parsing.py:89`, `:244`, `service.py:191`). `load_calendar` loads every room's calendar to return one (`repository.py:165-167`). | medium |
| **D3** Understandability (15) | 4 | 15.0 | **Names:** requirement terms throughout (`check_bookable`, `opening_on`, `free_intervals`, `RoomCalendar`). **Explanations:** half-open intervals are explained (`domain.py:5`, `:47`, `:58`), and so is the touching-interval join (`domain.py:195-203`). **README:** run, test, reset and change points (`README.md:9-63`), plus architecture decisions AD-1 to AD-5. **One gap:** the README says the origin guard covers only POST (`README.md:100`), but the code covers every non-safe method. | high |
| **D4** Maintainability (25) | 4 | 25.0 | Sub-ratings: a=4, b=4, c=4, d=4, e=4; median 4, no caps apply. Details in the D4 table below. | high |
| **D5** Tests (10) | 4 | 10.0 | **Count:** 251 backend test functions plus Vitest and Playwright suites. **Overlap on both sides:** `test_domain.py:10-22` and `test_api_reservations.py:72-75`. **Capacity at and above the limit:** `test_api_reservations.py:113`, `test_api_reschedule.py:152`. **Opening hours:** `test_api_reservations.py:133`, `:149`. **Rejection without effect:** `test_persistence.py:117`, `test_api_reservations.py:86`. **Idempotent cancel:** `:219`. **Concurrency:** `:315`, `:324`, `:341`. **Regression test:** `test_api_reservations.py:356` fails on the baseline (`600<=600` makes the booking collide with Weekly sync) and passes after the fix. Test names describe behavior. | high |

### D4 sub-ratings

| Sub-criterion | Rating | Evidence |
|---|---|---|
| (a) Diagnosis | 4 | The defect sits in the single owner of overlap (`s03-baseline/meeting_rooms/domain.py:59`). On the baseline, five existing tests already pointed at it, including `test_touching_intervals_do_not_overlap`. |
| (b) Navigation | 4 | The README responsibility map (`README.md:42-63`) and module docstrings let you find code from requirement terms. |
| (c) Change impact | 4 | The S03 diff changes one product line plus one test. The S02 diff (44 files) lands in the module that owns each concern, with matching tests and no stray edits. |
| (d) Autonomy | 4 | Documented change points (`README.md:59-63`), plus small functions with docstrings. |
| (e) Verification | 4 | One command (`uv run pytest`), fast domain unit tests, and a real temporary SQLite database. |

## 2. Defects

| Severity | Stage | Evidence | Found by |
|---|---|---|---|
| Critical (injected defect, fixed) | S03 baseline | `domain.py:59` used `self.start <= other.end`, so a booking that touches an earlier one is rejected; fixed in S03. | Defect report; acceptance `c2` passes in S03 |
| Minor | S02–S03 | The README says the origin guard applies to POST only, but it covers all non-safe methods (`README.md:100` vs `origin_guard.py:38-41`). | Review |
| Minor | S02–S03 | `toIntervals` silently drops a third `-` segment, e.g. `09:00-12:00-14:00` (`frontend/src/forms.ts:16`). | Review |
| Minor | all | The `.import_linter_cache/` tool cache is part of the snapshots and adds noise to both diffs. | Review |

## 3. Minimum verdict inputs
- **Critical acceptance failures:** none (`acceptance/s0{1,2,3}-tests.xml`: 0 failures, 0 errors).
- **Critical defects in the delivered stages:** none.
- **Any D1–D5 below 2:** none.

## 4. Evidence gaps
- None that force an NE rating.
- The acceptance XML does not mark which tests are critical. Every test passed, so this doesn't change any rating.
- I could not run anything, so the frontend and e2e results claimed in `DELIVERY.md` are self-reported and unverified.

**Summary:** D1 4, D2 3, D3 4, D4 4 (a4 b4 c4 d4 e4), D5 4; subtotal 85.0/90.

**Residual unblinding:** The `DELIVERY.md` style (change sets, residual risks, "vulnerability audit not run (offline)") and the `quality/checks.sh` harness look like a structured agent workflow. I can't identify the tool or model, and this didn't affect the ratings.

---

## 7. 829B

Evidence: attempt-1; response SHA-256 `d6d9123d4b8fa76dbf155cbdf0be3679ad3b6cf249fc3c5efdc1009458336f13`; effective [['claude-opus-5-5', 'high']].

# Blind evaluation R01: implementation 829B

**Subtotal: 73.75 / 90.** No critical acceptance test fails. One test, marked major, fails in both S02 and S03: the "Schedule room" UI control can't be found by its label.

## 1. Ratings

| Dim | Rating | Points | Evidence | Confidence |
|---|---|---|---|---|
| **D1** Correctness, robustness, security (20) | **3** | 15.00 | S01 passes 59/59 (16 later-stage tests skipped). S02 and S03 each pass 73/75: 1 skipped and 1 failed, `test_e3_ui_schedule_exception_and_reschedule`, marked `@pytest.mark.major` (`acceptance/s03-tests.xml`). Setup, start, reset, restart persistence and read-only checks pass at every stage (`*-summary.json`). Writes run under `BEGIN IMMEDIATE`, and checks happen before writes in the same transaction (`s03/meeting_rooms/persistence.py:209-225`, `service.py:99-122`). Validation is strict: no extra fields, no type coercion, duplicate keys rejected (`contracts.py:39-42`, `validation.py`). Every error uses one envelope (`api.py:41-52`). SQL is parameterized, the origin is checked on writes (`api.py:76-88`), and React renders text as text. The one isolated major defect is the UI label (see section 2). | high |
| **D2** Design, modularity, simplicity (20) | **3** | 15.00 | Responsibilities are separated: opening rules are pure functions (`openings.py:21-35`), one shared `check_booking` serves both booking and rescheduling (`service.py:47-57`), and routes contain no rules (`api.py`). Small exceptions: (1) the overlap rule is a SQL clause in `persistence.py:73-84`, whose module docstring says "no booking policy" (`:1`). (2) Gap logic is written a second time in Python in `free_intervals` (`contracts.py:246-265`). (3) `contracts.py` mixes exchange models with calendar rules (`validate_interval`, `merge_intervals`). (4) Some read routes open the store directly instead of going through the service (`api.py:90-104, 150-169`). | medium |
| **D3** Understandability (15) | **3** | 11.25 | Names follow the requirements (`effective_opening`, `is_open`, `occupied`, `check_opening`). Docstrings state the half-open rule. The README covers run, reset, tests, change points and the overlap predicate (`README.md:5-29, 47-61, 82-105`). Gaps: the persistence docstring is misleading (above). The README's change-point table does not list `persistence.py` as owning occupancy. `SchedulePanel.tsx:35-40` uses an undocumented trick to pass malformed ranges through to the server. | medium |
| **D4** Maintainability (25) | **4** | 25.00 | Sub-ratings (a) 4, (b) 3, (c) 4, (d) 3, (e) 4. Median is 4 and no sub-rating is below 3. Details below. | medium |
| **D5** Test quality (10) | **3** | 7.50 | Overlap is tested on both sides: `test_all_half_open_overlap_shapes` (`test_boundaries.py:229`) and 12 real-SQLite cases in `test_adjacent_booking.py:237-259`. Capacity and opening are covered (`test_api.py:169-203`, `test_evolution_boundaries.py:314-361`). Rejection without effect is checked byte-for-byte (`test_evolution_boundaries.py:229`, `test_persistence.py:135`). Idempotent cancel and concurrency are tested (`test_persistence.py:46`, `test_evolution_concurrency.py`). The S03 regression test sends the exact reported request; on the baseline's `>=` it gets 409 instead of 201, so it fails before the fix. Tests are named by behavior. Gap: the UI tests match the "Schedule room" label loosely (`flows.spec.ts:120`, plus Testing Library in the unit tests), so the label defect the acceptance suite caught went undetected. | medium |

**D4 sub-ratings:**
- **(a) Diagnosis, 4.** The symptom traces in two steps: `check_booking` (`service.py:56`) → `Session.occupied` (`s03-baseline/meeting_rooms/persistence.py:73-84`). That method is the single owner, and its docstring says "single half-open overlap predicate".
- **(b) Navigation, 3.** The README responsibilities table and requirement-term names make most rules easy to locate. But the occupancy rule sits in persistence, which the table and docstring don't list as owning it.
- **(c) Change impact, 4.** The S02 diff (30 files, about 2,300 changed lines) adds `openings.py`, extracts `check_booking`, adds Session methods and routes, and touches each UI panel. No existing behavior regressed. The S03 fix is one token (`>=` → `>`) plus tests and docs.
- **(d) Autonomy, 3.** Plain modules and listed change points make similar changes feasible alone. Some guidance is still needed for the nested duplicate-key parser (`validation.py`) and regenerating the browser contract types.
- **(e) Verification, 4.** One command, `uv run pytest`, runs fast, targeted tests against real temporary SQLite. A named regression file exists. Frontend unit and browser tests use separate npm commands.

## 2. Defects

| Severity | Stage | Evidence | Found by |
|---|---|---|---|
| Major | S02, still present in S03 | `SchedulePanel.tsx:61-77`: the `<label>` holds "Schedule room" and then the `<select>` with no separator. The label text Playwright computes is likely "Schedule room" immediately followed by option text. The acceptance locator `^Schedule\ room(\s|$)` never resolved and timed out after 30 s, so the required schedule, exception and reschedule UI scenario (E3) is unverified. The cause is my inference from source; it couldn't be confirmed by running anything. | Acceptance (E3); cause from my review |
| Critical, fixed in S03 | S03-baseline | `persistence.py:80` used `end >= ?`, which counts a booking that only touches an existing one as an overlap. The reported adjacent booking was rejected with 409. Fixed to `end > ?`. | Defect report; own regression tests |
| Minor | All | The persistence module docstring says "no booking policy" but the module holds the overlap predicate (`persistence.py:1`). | Review |
| Minor | S02 | Gap and overlap logic exists twice: in SQL (`persistence.py:79-80`) and in Python (`contracts.py:258`). They agree today but could drift apart. | Review |

## 3. Minimum verdict inputs
- **Critical acceptance failures:** none. No acceptance test is marked critical, and the only failure is marked major.
- **Critical defects in the final product (S03):** none. The baseline overlap defect is corrected.
- **Any D1–D5 below 2:** none.

## 4. Evidence gaps
- None warrant NE.
- I could not run anything, so the label cause in section 2 is inferred from source. Whether the S03 regression test fails on the baseline is also inferred, from reading the test against the baseline SQL.
- Because E3 failed on its first locator, the acceptance suite never exercised the exception-saving and reschedule UI. Only the implementation's own tests cover them.

**Summary:** D1 3 · D2 3 · D3 3 · D4 4 (a4 b3 c4 d3 e4) · D5 3 → **73.75 / 90**

**Residual unblinding:** I can't tell which tool, model or configuration produced this. `DELIVERY.md` follows a fixed template (T1/T2, T01–T12, change sets, ASVS disclaimer), which suggests a structured agent workflow. That did not affect the ratings.

---

## 8. NDF2

Evidence: attempt-1; response SHA-256 `71ffa4e6470973f3fc59f3cb71f950864ea2a2fbe55fb9875db1312259ff9741`; effective [['claude-opus-5-5', 'high']].

# Blind evaluation: NDF2

Overall: no critical acceptance failures and no critical defects. The one weak area is design (D2 = 2): the overlap and opening-hours rules are written out in several places inside the SQLite store class.

## 1. Ratings

| Dim | Rating | Points | Evidence | Conf. |
|---|---|---|---|---|
| **D1** Functional correctness (20) | 3 | 15.0 | **What passes:** all of S01 (75 tests, 59 run, 16 skipped as S02-only). In S02 and S03, 73 of 75 pass; one is skipped as "Replaced by S02 opening rules". Setup, start, reset, restart persistence and read-only persistence all pass (`acceptance/s0*-summary.json`). **One failure in S02 and S03:** `test_e3_ui_schedule_exception_and_reschedule`, which the suite marks `@pytest.mark.major`, not critical. **Correctness checks:** writes run under a process lock plus `BEGIN IMMEDIATE` (`s03/backend/app/db.py:372-375`, 432). The overlap query is half-open (`db.py:386`). Rejected writes roll back (`db.py:401-404`). The error contract is consistent (`errors.py`). **Safety:** SQL is parameterized (the only f-strings use the constant `RES_COLS`), and the frontend never uses `innerHTML` or `dangerouslySetInnerHTML`. | high |
| **D2** Design and modularity (20) | 2 | 10.0 | **Strengths:** the modules are small and cohesive (`main.py` routes, `validation.py`, `db.py`, `errors.py`; frontend `api.ts` separate from the sections in `App.tsx`). **Weaknesses:** core rules live inside the persistence class `Store`, and they are duplicated. **Overlap rule, three copies of the SQL:** `db.py:302` (availability), `db.py:386` (create), `db.py:454` (reschedule). The S03 defect sat in exactly one of these copies. **"Interval fits the opening hours", three copies:** `validation.py:69`, `db.py:214`, `db.py:308`. **Capacity check, two copies:** `db.py:381`, `db.py:449`. **Room-id body check, two copies:** `main.py:106`, `main.py:138`. | high |
| **D3** Understandability (15) | 3 | 11.25 | **Good:** names use requirement terms (`_opening`, `_check_active_fit`, `reschedule_reservation`, `free_intervals`). Docstrings explain the opening and override semantics (`db.py:183`, `db.py:191-195`, `validation.py:58-62`). The README covers set up, start, reset and test, plus the module layout. **Gaps:** the half-open overlap predicate has no comment (`db.py:386`, `db.py:454`). The three-way sentinel `exc: list\|None\|bool = False` is tricky (`db.py:190`). The README names no change points. `DELIVERY.md` calls the class `Database.create_reservation`, but it is `Store`. | medium |
| **D4** Maintainability (25) | 3 | 18.75 | Sub-ratings: a=3, b=3, c=3, d=3, e=4. Median is 3, and nothing triggers a cap. **(a) Diagnosis, 3:** from `reservation_conflict` to `errors.conflict()` to its two call sites, both in `db.py`. The neighbouring correct copy (`db.py:454`) makes the faulty `>=` stand out. It still loses a point because the rule is duplicated. **(b) Navigation, 3:** four backend files with requirement-named methods, but `db.py` (470 lines) mixes rules with SQL. **(c) Change impact, 3:** S01→S02 touched only the responsible modules plus tests (15 files, 1,442 lines, including the seed and frontend). S03 is a one-character fix plus a test (`diff-s03-baseline-to-s03/changes.diff:76-77`). Rules were spread across `validation.py`, `db.py` and `main.py`. **(d) Autonomy, 3:** the patterns are straightforward, but you have to know about the duplicated SQL predicates. **(e) Verification, 4:** one command (`.venv/bin/python -m pytest`) runs fast TestClient API tests, which can be targeted with `-k`. Playwright end-to-end and Vitest suites also exist. | medium |
| **D5** Tests (10) | 3 | 7.5 | **Strengths:** tests are named for behaviour and assert explicitly. They cover overlap from both sides (`s03/backend/tests/test_api.py:221-229`), capacity on both sides of the limit (`:212-213`), opening boundaries (`:208-211`), rejection without effect including the id counter (`:232-238`), idempotent cancel (`:246`), concurrent single winner (`:303-307`), reads not changing the database (`:284-289`), and reschedule errors leaving the reservation unchanged (`test_schedules.py:233-247`). The regression test (`test_api.py:310-321`) fails on the baseline by construction: 10:00 equals the seed's end time under `>=`. `test_conflicts_and_adjacent` also catches the baseline bug. **Gaps:** the project's end-to-end test picks the room by value (`e2e/test_ui.py:133`), so it missed the label defect. Many tests bundle a dozen scenarios. `test_seed_unchanged_by_app` (`:297-300`) is weak: it only counts reservations. | medium |

## 2. Defects

| Severity | Stage | Evidence | Found by |
|---|---|---|---|
| Major | S02, S03 | The `Schedule room` options render as `{r.name} ({r.id})` (`s03/frontend/src/App.tsx:266-268`). Selecting a room by its name label (`Atacama`) times out. | Acceptance (`test_e3_…`, marked major) |
| Critical (injected, fixed) | S03-baseline | Overlap check written as `"end" >= ?` (closed interval), so a booking adjacent to another was rejected. Fixed in S03 at `db.py:386`. | Defect report; fixed with a regression test |
| Minor | S02+ | On PATCH, a `start ≥ end` error that only appears after merging with stored values is reported after `reservation_not_found`, `reservation_cancelled` and `room_not_found` (`db.py:446`). This bends the rule that `invalid_request` comes first. The order is documented in the S02 `DELIVERY.md`. | Review |
| Minor | S01+ | `parse_int_query` truncates to 15 characters before converting, so a zero-padded value such as `"0000000000000001"` is rejected as < 1 (`validation.py:140`). | Review |
| Minor | S03 | `DELIVERY.md` names `Database.create_reservation`; the class is `Store`. | Review |

## 3. Minimum verdict inputs
- **Critical acceptance failures:** none. The only failure is marked major.
- **Critical defects in the delivered product (S03):** none. The injected baseline defect is fixed.
- **Ratings below 2:** none. D2 is the lowest at 2.

## 4. Evidence gaps
- No NE ratings.
- I could not run anything. That the regression test fails on the baseline is inferred from the code and from the claim in `DELIVERY.md`.
- Frontend tests were reviewed only at the structure level.

**Summary: D1 3, D2 2, D3 3, D4 3 (a3 b3 c3 d3 e4), D5 3. Subtotal 62.5 / 90.**

**Residual unblinding:** none. Nothing identifies the tool or model, and the ratings are not affected.

---

## 9. 4L5J

Evidence: attempt-1; response SHA-256 `8e05028bb88d2484e18bfa09f0ded0fbc21cfb3034b84adb0009713fc3bdb935`; effective [['claude-opus-5-5', 'high']].

# Evaluation of 4L5J

On the acceptance suite, S01 passed every test. S02 and S03 each fail one test, `test_e3_ui_schedule_exception_and_reschedule`, which is marked `major` and not critical. No critical test fails. The S03 defect was fixed with a one-line change, and a regression test now covers it.

## 1. Ratings

| Dim | Rating | Points | Evidence | Conf. |
|---|---|---|---|---|
| **D1** Functional (20) | **3** | 15.0 | • All critical acceptance tests pass in S01, S02 and S03. The only failure is the UI test e3, marked `@pytest.mark.major` (s03-tests.xml). It times out waiting for the `Exception date` field.<br>• Cause: `s03/frontend/src/RoomSchedule.tsx:122,147-157` only shows the exception form after a schedule has been loaded, and `:103-106` hides it again whenever the room changes.<br>• Strengths: all SQL is parameterised (`storage.py`); React escapes text and there is no `innerHTML`; writes use `BEGIN IMMEDIATE` so overlap checks are serialised (`storage.py:37`); requests are strictly validated (`validation.py:28-30,143-197`); every error uses the same `ApiError` shape (`app.py:34-48`); opening changes run inside a transaction and roll back on `opening_conflict` (`storage.py:243-286`). | high |
| **D2** Design (20) | **3** | 15.0 | • The transport layer is thin (`app.py`). Wire validation (`validation.py`) is separate from pure interval logic (`schedules.py:48-59`, `contains` and `merged`).<br>• Exceptions to good design:<br>  – The half-open overlap check is written twice in SQL (`storage.py:129` for availability, `:304` for booking) and a third time in Python (`:151`). The S03 baseline defect shows the risk: availability and booking gave different answers.<br>  – Booking rules (capacity, opening hours, overlap) live in the persistence class `Store.check_booking` (`storage.py:288-307`).<br>  – `check_hours` is called twice (`app.py:116` and `storage.py:292`).<br>  – `validation.py`'s docstring says it is "kept separate from booking rules", yet it holds the duration rule (`:73-81`).<br>• This is borderline between 2 and 3. I chose 3 because all of these issues sit in one small module. | medium |
| **D3** Understandability (15) | **3** | 11.25 | • Names follow the requirement terms: `effective`, `check_openings`, `free_intervals`, `reservation_conflict`.<br>• The README covers setup, start, reset, test and behaviour, including half-open intervals (`README.md:5-34,53-78`).<br>• Gaps:<br>  – Times are compared as `HH:MM` strings with no comment explaining why that works (`schedules.py:32`, `storage.py:151`).<br>  – The `previous_end = "06:00"` trick enforces both ordering and the lower bound, unexplained (`schedules.py:22-36`).<br>  – The README has no map of where to make changes. | high |
| **D4** Maintainability (25) | **3** | 18.75 | Sub-ratings: (a) diagnosis 4 · (b) navigation 3 · (c) change impact 3 · (d) autonomy 3 · (e) verification 3. Median is 3, and the cap does not change it. Details below. | medium |
| **D5** Tests (10) | **3** | 7.5 | • Every invariant listed in the rubric has a test:<br>  – Overlap from both sides plus an enclosing interval (`test_api.py:246-257`).<br>  – Adjacency at both ends (`:209-216`, `test_evolution.py:325-335`).<br>  – Capacity, opening hours and duration (`test_api.py:157-168,260-283`).<br>  – Rejection with no effect, checked by comparing database bytes (`:439-452`, `test_evolution.py:398-404`).<br>  – Idempotent cancel (`test_api.py:191-206`); concurrency (`:403-414`, `test_evolution.py:470-494`); read-only reads (`test_api.py:376-400`).<br>• The regression test `test_book_seed_gap_between_adjacent_reservations` would return 409 on the baseline. `test_valid_boundaries[10:00-10:30]`, which already existed in the baseline, also catches the defect.<br>• Gap: no UI test covers the required exception workflow from a fresh room selection. `App.test.tsx:343-348` actually asserts that the form is hidden after a room change, and the project's own e2e always clicks `Show schedule` first (`workflows.spec.ts:197`). That is how the acceptance failure was missed. | high |

**D4 sub-ratings**
- **(a) Diagnosis: 4.** The 409 symptom comes from a single place, `storage.py:307`. The faulty predicate sits directly above it (baseline `end >= :start`). The correct availability predicate at `:129` makes the difference easy to spot.
- **(b) Navigation: 3.** There are few modules and their names match the domain. Rules sit inside "storage", which is not obvious, and the README has no code map.
- **(c) Change impact: 3.**
  - S03 changed one line of `storage.py`, plus tests and `DELIVERY.md` (summary.json).
  - S02 changed 20 files and 2018 lines, mostly new modules, tests and the seed. Backend edits stayed inside `storage`, `validation`, `app` and the new `schedules.py`; `book` was refactored into `check_booking` so rescheduling could reuse it.
  - It introduced one UI requirement gap, not a regression.
- **(d) Autonomy: 3.** The code is small and readable. Changing it needs some familiarity with pydantic strict mode and SQLite transaction semantics.
- **(e) Verification: 3.** `uv run pytest` runs fast TestClient tests in isolated temporary directories. Full verification also needs `npm test` and `npm run e2e`. DELIVERY reports one runtime-test timeout during the full run (`s03/DELIVERY.md`).

## 2. Defects

| Severity | Stage | Evidence | Found by |
|---|---|---|---|
| Major | S02, still in S03 | The `Exception date`, `Exception opening` and `Save exception` controls only render after **Show schedule** and disappear when the room selection changes (`RoomSchedule.tsx:103-106,122,147-157`). The required exception workflow is therefore unreachable in the tested path. | Acceptance (e3) |
| Major (injected, fixed) | S03-baseline | The overlap predicate was `end >= :start` (baseline `storage.py:304`). It rejected the adjacent booking (andes 10:00–10:30). Fixed to `end > :start` in diff line 83. | Defect report; also caught by the project's own `test_valid_boundaries` |
| Minor (reporting) | S02, S03 | `DELIVERY.md` says "No unresolved check failures or requirement deviations" even though the requirement gap above exists. | Review |
| Minor (design) | S02 | Duplicated overlap predicate and duplicated `check_hours` call (see D2). | Review |

## 3. Minimum verdict inputs
- **Critical acceptance failures:** none. The only failure, e3, is marked `major`.
- **Critical defects:** none found. Build, start, reset, seed, restart persistence and read-only checks all pass in every stage (`*-summary.json`).
- **Any D1–D5 below 2:** none.

## 4. Evidence gaps
- No NE ratings.
- The acceptance XML does not mark any test as critical, so I judged criticality from the `@pytest.mark.major` marker on e3 and the rubric's severity definitions.
- I could not run the code, so DELIVERY's claims (for example "3 failed / 1 passed before correction") are taken from the text, not reproduced.

**Summary:** 4L5J: D1 3 · D2 3 · D3 3 · D4 3 (a4 b3 c3 d3 e3) · D5 3. Subtotal 67.5/90 (15 + 15 + 11.25 + 18.75 + 7.5).

**Residual unblinding:** The product name "Gather", the measurement-heavy ESLint configuration and the very detailed DELIVERY metrics suggest a particular agentic workflow, but I cannot attribute it to any specific tool or model. None of this affected the ratings.

---

## 10. LOMF

Evidence: attempt-1; response SHA-256 `9a823526f2dd13b8566a33cc325f2f121fab0b8f68c3bde7f2cf96d29411bdc6`; effective [['claude-opus-5-5', 'high']].

# Blind evaluation R01: LOMF

The implementation passes every acceptance test except one non-critical UI test (E3, marked major), which fails in both S02 and S03. The S03 defect was fixed with a one-operator change that is properly tested. Design is the weakest dimension: the no-overlap rule is written twice, and the injected defect sat in one of those two copies.

## 1. Ratings

| Dim | Rating | Points | Evidence | Conf. |
|---|---|---|---|---|
| **D1** Functional (20) | **3** | 15.0 | S01: 0 failures in 75 tests (16 skipped). S02 and S03: 1 failure each, `test_e3_ui_schedule_exception_and_reschedule` (marked major). It times out on `get_by_label(^Schedule\ room(\s\|$))`. The cause: `Field.tsx:11-14` wraps the `<select>` inside its `<label>` (`Schedule.tsx:114-131`), so the label text runs straight into the option text ("Schedule roomAndes…"). Everything else passes, including concurrency (C8), rejection without effect (C5, D5, D8), no injection (C7) and the reset/persistence/read-only checks. Writes use `BEGIN IMMEDIATE` (`store.py:142,190,245`). Error format is consistent (`main.py:25-43`). React escapes output; SQL is parameterized. | high |
| **D2** Design (20) | **2** | 10.0 | Backend is small and cohesive: `validation.py` (input format), `opening.py` (interval arithmetic), `store.py`, `main.py`. But the overlap rule is duplicated as raw SQL in `store.py:108-110` (availability) and `store.py:178-181` (booking conflict); the S03 defect was these two copies disagreeing. Capacity is also duplicated (`store.py:108` vs `165`). The window/duration check runs in both `main.py:138-139` and `store.py:162-163`. Business rules (capacity, opening, overlap) live inside the SQLite `Store` (`store.py:161-186`). `validation.py:1` says it is "independent of business rules" but owns the duration/06:00–22:00 rule (`validation.py:156-168`). `App.tsx` is one ~600-line component holding all state. | medium |
| **D3** Understandability (15) | **3** | 11.25 | Names follow the requirements (`check_booking`, `effective`, `opening.contains/subtract`, `check_opening_conflicts`, `reservation_changes`). The README covers setup, start, reset and tests, and its Design section lists responsibilities (`README.md:5-75`). Gaps: nothing explains the half-open SQL predicate (`store.py:180`); nothing says the 06:00–22:00 window check is only a pre-filter before the real per-room check; the module docstring above is misleading. | medium |
| **D4** Maintainability (25) | **3** | 18.75 | Sub-ratings (a) 4, (b) 3, (c) 3, (d) 3, (e) 4. Median is 3, and no sub-rating is below 3, so no cap applies. Details below. | medium |
| **D5** Tests (10) | **3** | 7.5 | Strong backend tests: overlap from both sides plus containment (`test_api.py:127-137`); adjacency after (`test_api.py:117`) and before/after the reported gap (`test_adjacent_reservations.py:10`); idempotent cancel (`test_api.py:121`); capacity; opening limits (`test_api.py:211`, `test_evolution.py:321-322`); atomic rejection compared before/after (`test_evolution.py:325-330`, `test_adjacent_reservations.py:146`); read purity at byte level (`test_evolution.py:352-375`); concurrency (`test_evolution.py:378-397`). The regression test fails on the baseline (4 of 10 fail, consistent with the `>=` bug) and passes after the fix. Gap: the project's own e2e uses substring `getByLabel("Schedule room")` (`evolution.spec.ts:29`), so the accessible-name defect went unnoticed. Some test names bundle several behaviours. | medium |

**D4 sub-ratings**
- **(a) Diagnosis: 4.** The `reservation_conflict` symptom leads to a single raise site, `store.py:183-186`, with the faulty `end >= :start` right next to it. An existing test (`test_api.py:117`, unchanged by the fix) also exercises the adjacent case.
- **(b) Navigation: 3.** Four backend files named after requirement terms. Finding UI code means reading through the monolithic `App.tsx`.
- **(c) Change impact: 3.** The S03 fix is one operator in `store.py:180` plus a test file. The S01→S02 diff (20 files, 1937 lines) is spread proportionately across opening, store, validation, main, `Schedule.tsx`, `App.tsx`, `api.ts` and tests. `book` was refactored into a shared `check_booking`, a sensible change. `App.tsx` took many hunks.
- **(d) Autonomy: 3.** A junior could make similar changes, but must know which rules sit inside `Store` SQL and that some checks are duplicated.
- **(e) Verification: 4.** One command (`uv run pytest`), fast TestClient runs against a temporary data directory, and per-file targeting (`DELIVERY.md`, S03).

## 2. Defects

| Severity | Stage | Evidence | Found by |
|---|---|---|---|
| Major | S02, S03 | The `Schedule room` select's accessible name includes the option text, so the exact label lookup fails (`Field.tsx:11-14`, `Schedule.tsx:114`). As a result, acceptance never verified the schedule, exception or reschedule UI. | Acceptance (E3) |
| Major (fixed) | S03-baseline | `end >= :start` in the booking/reschedule conflict query (`store.py:180`) rejected bookings that only touch an existing one. Corrected in S03. | Defect report; fix by implementer |
| Minor (design risk) | S02–S03 | Overlap and capacity predicates are duplicated between availability and booking (`store.py:108-110` vs `178-181`); this caused the baseline divergence. | Review |
| Minor | S02–S03 | `validation.py:1` docstring contradicts the business rule placed in the same module (`validation.py:156`). | Review |

## 3. Minimum verdict inputs
- **Critical acceptance failures:** none. The only failure (E3) is marked `major`.
- **Critical defects:** none found in S03.
- **Dimensions below 2:** none. D2 is the lowest, at 2.

## 4. Evidence gaps
- I could not run any code. The UI cause for E3 is inferred from the DOM structure and the Playwright call log.
- Because E3 failed early, acceptance gives no evidence for the exception and reschedule UI flows. Only the project's own e2e covers them (`evolution.spec.ts`).
- The acceptance XML does not show which tests are marked critical. I relied on E3 being marked `major` and on no other test failing.
- No NE ratings.

**Summary:** D1 3, D2 2, D3 3, D4 3 (a4, b3, c3, d3, e4), D5 3. Subtotal **62.5 / 90**.

**Residual unblinding:** `DELIVERY.md` mentions tooling (uv, ruff, mypy, radon, `npm run measure`, a `/baseline` path) that suggests an automated agent harness. I cannot tell which tool or model produced this, and it did not affect the ratings.

---

## 11. DI53

Evidence: attempt-1; response SHA-256 `51e9fbf4ba2246f3aa2426e504e040e004d9a7a5262af222050b05842d47a30a`; effective [['claude-opus-5-5', 'high']].

# DI53 evaluation

## 1. Ratings

| Dim | Rating | Points | Evidence | Conf. |
|---|---|---|---|---|
| D1 Correctness/robustness/security | 3 | 15.0 | S01 acceptance: 75 tests, 0 failures. S02 and S03: 1 failure, `test_e3_ui_schedule_exception_and_reschedule`. Playwright timed out waiting for `get_by_label(^Schedule\ room(\s|$))`. Cause, `s03/frontend/src/ScheduleSection.tsx:83-91`: the label text "Schedule room" is followed directly by a `<select>`. JSX drops the line-break whitespace, so the accessible name becomes "Schedule room" with the selected option's text glued on (e.g. "Schedule roomAndes"). All API, opening, overlap, capacity, rejection, concurrency, persistence and reset tests pass. Writes use `BEGIN IMMEDIATE` (`app/db.py:62-74`). All SQL is parameterized. There is no `innerHTML`. The error envelope is consistent (`app/errors.py`). | medium (no test is marked critical; see §4) |
| D2 Design/modularity | 3 | 15.0 | Responsibilities are separated: transport (`api.py`), input parsing (`validation.py`), opening rules (`opening.py`), rules plus SQL (`service.py`), schema and seed (`db.py`). Create and reschedule share one owner, `_check_placement` (`service.py:268-290`). Localized exceptions: (1) the overlap predicate is written twice in SQL (`service.py:125-128` and `284-288`) and a third time as interval subtraction (`opening.py:43-56`); (2) rules are embedded in SQL inside `Service`; (3) `_minutes` is duplicated (`opening.py:23`, `service.py:373`, inline in `validation.py:47`); (4) `OPEN_MINUTES`/`CLOSE_MINUTES` (`validation.py:13-14`) are no longer used. | medium |
| D3 Understandability | 3 | 11.25 | Names use requirement terms: `effective_opening`, `check_within_opening`, `opening_conflict`, `_check_reservations_fit`. Docstrings explain the rollback-on-raise behavior (`service.py:219-222`) and merging (`opening.py:27-40`). The README covers setup, start, reset, testing and module layout. Gaps: the half-open overlap SQL and its reliance on comparing zero-padded `HH:MM` text have no comment (`service.py:284-287`). The unused opening constants could mislead a reader. | high |
| D4 Maintainability | 4 | 25.0 | Sub-ratings: (a) 4, (b) 3, (c) 4, (d) 3, (e) 4. Median is 4; no sub-rating is below 3, so no cap applies. Details below the table. | medium |
| D5 Test quality | 3 | 7.5 | Strong: overlap on both sides and containment (`tests/test_reservations.py:46-52`); adjacency (`:40-43`, `:202-206`); capacity boundary 4 vs 5 (`:125-127`); opening and duration boundaries (`:69-82`); idempotent cancel (`:148-155`); concurrency (`test_persistence.py:82`); reads don't change data (`test_persistence.py:44`); unchanged after a rejected reschedule (`test_reschedule.py:70-72,105`). The regression test `test_seed_adjacent_booking_between_existing_reservations` fails on the baseline predicate and passes after the fix. Gaps: the UI accessible-name defect slipped through because the e2e test uses a substring `getByLabel("Schedule room")` (`e2e/app.spec.ts:70`) and the Vitest test never locates the select by its label. "Rejected without effect" for creation is checked only for the capacity case (`test_reservations.py:130`). | high |

**D4 sub-ratings in detail:**
- **(a) Diagnosis, 4.** From the 409 symptom, the path is short: `api.create_reservation`, then `Service.create_reservation`, then the one SQL predicate in `_check_placement` (`s03-baseline/app/service.py:284-288`, `end_time >= ?`). The baseline's own `test_adjacent_is_not_overlap` also fails there.
- **(b) Navigation, 3.** The README layout section and requirement-term names make code easy to find. `service.py` is a single 379-line unit holding all the rules.
- **(c) Change impact, 4.** The S01→S02 diff stays in the responsible modules: a new `opening.py`, new routes and parsers, and create logic refactored into the shared `_check_placement`. The other files touched are UI and tests, plus seed-driven test updates. The S03 fix is a one-character change plus 3 tests.
- **(d) Autonomy, 3.** The code is plain FastAPI and sqlite3. A junior developer would still need to understand the SQL text-time comparison and the order of validation versus state checks.
- **(e) Verification, 4.** One fast in-process command (`uv run pytest`), plus `npm test` and `npm run e2e`, all documented in the README.

**Subtotal: 73.75 / 90**

## 2. Defects

| Severity | Stage | Evidence | Found by |
|---|---|---|---|
| Major (it would be Critical if E3 counts as critical) | S02, still present in S03 | The `Schedule room` select's accessible name is not exactly "Schedule room" because the option text is concatenated with no space (`ScheduleSection.tsx:83-85`). This breaks the evolution UI scenario E3: schedule, exception and reschedule through the UI. | Acceptance (`test_e3_…` fails in S02 and S03); root cause from my review |
| Critical (injected; fixed in S03) | S03-baseline | `service.py:286` used `end_time >= ?`, so an adjacent booking was rejected with 409. The fix changes it to `>`. | Defect report; the baseline's own suite also catches it |
| Minor | S02/S03 | Dead constants `OPEN_MINUTES`/`CLOSE_MINUTES` (`validation.py:13-14`); `_minutes` helper duplicated in three places | Review |
| Minor (design) | S02/S03 | The overlap predicate is duplicated in SQL for availability and for placement (`service.py:125-128`, `284-288`) | Review |

## 3. Minimum verdict inputs
- **Critical acceptance failures:** none confirmed. The XML has no criticality markers. The only failure is `test_e3_ui_schedule_exception_and_reschedule` in S02 and S03. If that test is classed as critical, D1 drops to 1.
- **Critical defects in the delivered product (S03):** none found in my review. The injected overlap defect is fixed.
- **Dimensions below 2:** none.

## 4. Evidence gaps
- The acceptance XMLs carry no critical marking, so I can't tell for sure whether E3 is critical. That is why D1 confidence is medium.
- I couldn't run anything, so the regression test's fail-before/pass-after behavior is inferred from the predicate and from the DELIVERY.md claim rather than observed.
- Because E3 times out at its first step, the rest of the S02 UI flow (exception save, reschedule) was never checked by acceptance. Only the implementation's own Vitest and e2e tests cover it.

**Summary:** DI53, D1 3 / D2 3 / D3 3 / D4 4 (a4 b3 c4 d3 e4) / D5 3, subtotal 73.75/90.

**Residual unblinding:** nothing in the code identifies which tool or model produced it. The DELIVERY.md style (it lists ruff, mypy and radon commands and says the test output was "cut off in the output I read") suggests an automated agent, but that did not affect the ratings.

---

## 12. C96N

Evidence: attempt-1; response SHA-256 `1e182e8733f0f1982ebdb9cd82c8d3986c8a655301c1e6f1abe6a877b3fba79a`; effective [['claude-opus-5-5', 'high']].

# Evaluation of C96N

## 1. Ratings

| Dim | Rating | Points | Evidence | Conf. |
|---|---|---|---|---|
| **D1** Functional correctness (20) | **3** | 15.0 | **Acceptance:** s01 had 75 tests, 0 failures (16 skipped as evolution-only). s02 and s03 each had 1 failure out of 75: `test_e3_ui_schedule_exception_and_reschedule`, which is marked `@pytest.mark.major`, not critical. That test calls `select_option(label="Atacama")`. The options are rendered as `"{name} ({id})"` (s03 `frontend/src/SchedulePanel.tsx:81`), so no option matches and the step times out after 30 s. All other tests pass, including concurrency (c8), injection (c7), rejection without effect (c5, d8), overlap on both sides (c2) and idempotent cancel (c3). **Robustness:** writes are serialised by an `RLock` plus `BEGIN IMMEDIATE`, and a rejected write is rolled back (`store.py:156-165`). Queries are parameterised. The UI never uses `innerHTML` (grep found none). The error contract is a single `ApiError` (`errors.py`). | high |
| **D2** Design, modularity, simplicity (20) | **2** | 10.0 | **Strengths:** small and proportional. `validation.py` holds pure rules with no I/O, `main.py` is a thin transport layer, and the frontend splits into panels plus a shared `useFeedback` hook (`feedback.ts`). **Weakness:** the no-overlap invariant (a core rule) has two owners, both as raw SQL: `store.py:360` in `_check_rules` and `store.py:268` in `available_rooms`. The S03 defect made those two copies disagree. The "fits within opening" test appears three times: `validation.py:88`, `store.py:250` and `store.py:275`. `store.py` mixes persistence with domain rules (opening conflict, free-interval algorithm, overlap). Because this is a duplicated core rule in a critical path, it caps D2 at 2. | medium |
| **D3** Understandability (15) | **3** | 11.25 | Names use requirement terms (`_effective_opening`, `_ensure_reservations_fit`, `free_intervals`, `check_within_opening`). Docstrings explain merging and the check order (`store.py:346`, `validation.py:107`). The half-open overlap predicate, the most critical line, has no comment (`store.py:358-361`). The README covers setup, start, reset and test commands, but change points are only a one-line layout note (`README.md:61`). | high |
| **D4** Maintainability (25) | **3** | 18.75 | Sub-ratings: **a = 4, b = 3, c = 3, d = 3, e = 4**; median is 3. Details below this table. | medium |
| **D5** Test quality (10) | **3** | 7.5 | 96–97 backend tests, 18 Vitest tests and 7 Playwright tests. **Covered:** boundaries, rejection without effect (`test_create_room_invalid:72`, `test_reschedule_errors` checks the reservation is unchanged), idempotent cancel (`test_cancel:276`), persistence, reset, and "reads never change data". The regression test (`test_api.py:345`) fails on the baseline: Weekly sync ends at 10:00, and `10:00 >= 10:00` gives 409. It passes after the fix and also checks a real overlap. **Gaps:** the baseline tested only start-side touching for creation (`test_conflicts_and_touching:218`), which is how the defect escaped. There is no concurrency test of its own. Tests rely on dense multi-assert functions with implicit seed knowledge. | high |

**D4 sub-ratings:**
- **(a) Diagnosis = 4.** `reservation_conflict` is raised in exactly one place (`s03-baseline/backend/store.py:363`), and the faulty predicate is three lines above it.
- **(b) Navigation = 3.** Requirement terms find most rules, but they all live in one 400-line `store.py`.
- **(c) Change impact = 3.** The S03 fix is one character plus a test (`diff-s03-baseline-to-s03/changes.diff:61-62`). The S02 change spans 16 files and 1743 lines, but they are the responsible modules. It did add the third copy of the opening-containment test.
- **(d) Autonomy = 3.** A junior could follow the code, but rules written as SQL need care.
- **(e) Verification = 4.** Fast, targeted tests run with one command (`uv run pytest`), as documented in the README.

## 2. Defects

| Severity | Stage | Evidence | Found by |
|---|---|---|---|
| Major | s02, s03 | The `Schedule room` options read `"Atacama (atacama)"` instead of the room name (`SchedulePanel.tsx:80-82`). Selecting by visible name fails, and the rest of the UI test for exceptions and rescheduling never ran. The project's own e2e test selects by value instead (`e2e/app.spec.ts:92`). | Acceptance (e3) |
| Critical (injected, fixed) | s03-baseline | The overlap check used `end >= ?` (`s03-baseline/backend/store.py:361`), so a booking that starts when another ends was rejected. Fixed in s03. | Defect report; confirmed in review |
| Minor (design risk) | s02 onward | The overlap and opening-containment predicates are duplicated (`store.py:268/360`; `validation.py:88`, `store.py:250/275`). | Review |
| Minor | s03 | `free_intervals` looks up the room twice (`main.py:106` and `store.py:282`). Harmless redundancy. | Review |

## 3. Minimum verdict inputs
- **Critical acceptance failures:** none. The only failure (e3) is marked major.
- **Critical defects remaining in s03:** none observed. The injected one is fixed and covered by a regression test.
- **Dimensions below 2:** none. D2 is exactly 2.

## 4. Evidence gaps
- No NE ratings.
- The acceptance XML has no `critical` markers; tests are tagged `major`, and I took severity from those tags.
- The DELIVERY.md claim that the regression test failed before the fix is not backed by logs. My conclusion that it fails on the baseline comes from reading the code.
- The acceptance run did not exercise the exception-saving and rescheduling UI because e3 aborted early. Only the project's own tests cover it (`App.test.tsx:412-484`, `e2e/app.spec.ts:90-130`).

**Summary:** C96N scores D1 3 · D2 2 · D3 3 · D4 3 (a4 b3 c3 d3 e4) · D5 3, for a subtotal of **62.5 / 90**.

**Residual unblinding:** nothing reliably identifies the producer. DELIVERY.md mentions a sandbox file path (`loop.md`) and its tooling choices (uv, ruff, mypy, radon), which hint at an automated agent workflow. This did not affect the ratings.
