## 1 `ReportService.create_report`

### Control Flow Graph

- ![](../../data/img/create_report_cfg.png)

### Atomic Conditions
The method contains the following decision points:

| ID | Decision Node | Atomic Conditions |
|----|--------------|-------------------|
| C1 | `category_id is not None` | Single condition |
| C2 | category id conversion | a: conversion succeeds — b: conversion raises exception |
| C3 | `resolved_category_id` truthiness | Single condition |
| C4 | `not category or not category.is_active` | a: category is None — b: category.is_active is False |
| C5 | `not title or not description` | a: title missing — b: description missing |
| C6 | `latitude is None or longitude is None` | a: latitude is None — b: longitude is None |
| C7 | coordinate conversion | a: conversion succeeds — b: conversion raises exception |
| C8 | `photo and photo.filename` | a: photo exists — b: photo.filename exists |
| C9 | `not valid_photos` | Single condition |
| C10 | `len(valid_photos) > 3` | Single condition |

For C4, if `category` is None, the condition `category.is_active` is not evaluated due to short-circuit evaluation.
For C5 and C6, the second condition is evaluated only if the first one is False.
For C8, `photo.filename` is evaluated only if `photo` exists.
Therefore, combinations where the second condition is evaluated while the first one is False are **not feasible**.

### Structural Lower Bound

The method has two possible output categories:

- `ValidationError`
- successfully created and returned `Report`

Although there are several validation branches, all failure paths produce the same output category: a `ValidationError`.

Therefore, the minimum set of test cases needed to cover all possible outputs is:

- one test where a validation error is raised;
- one test where the report is successfully created and returned.

Minimum tests required: **2**.

### Node Coverage

**Objective:** every node in the CFG must be visited at least once.

To obtain node coverage, the test suite must include all validation exits and the successful path.

| Test | Path |
|------|------|
| T1 | malformed category id → `ValidationError` |
| T2 | inactive category → `ValidationError` |
| T3 | missing title → `ValidationError` |
| T4 | missing coordinates → `ValidationError` |
| T5 | invalid coordinate conversion → `ValidationError` |
| T6 | no valid photos → `ValidationError` |
| T7 | more than 3 valid photos → `ValidationError` |
| T8 | valid input with one photo → create report, save one photo, add status entry, commit, return report |
| T9 | valid input with multiple photos → loop executes more than once, all photos saved, commit, return report |

### Edge Coverage

**Objective:** every branch edge in the CFG must be traversed at least once.

The tests T1–T9 cover all relevant edges:

- successful and failing category conversion;
- active and inactive category;
- present and missing title/description;
- present and missing coordinates;
- successful and failing coordinate conversion;
- empty, valid, and excessive photo lists;
- loop not completed because of no valid photos;
- loop executed once;
- loop executed multiple times;
- final successful persistence path.

### Condition Coverage

**Objective:** every feasible truth value of each atomic condition must be tested.

| Condition | True covered by | False covered by |
|----------|-----------------|------------------|
| `category_id is not None` | T1, T8, T9 | T2 alternative missing-category-id case |
| category conversion raises exception | T1 | T8, T9 |
| `resolved_category_id` truthiness | T8, T9 | T2 alternative missing-category-id case |
| `category is None` | T2 alternative missing-category case | T8, T9 |
| `category.is_active is False` | T2 | T8, T9 |
| `title missing` | T3 | T8, T9 |
| `description missing` | T3 alternative missing-description case | T8, T9 |
| `latitude is None` | T4 | T8, T9 |
| `longitude is None` | T4 alternative missing-longitude case | T8, T9 |
| coordinate conversion raises exception | T5 | T8, T9 |
| `photo exists` | T8, T9 | T6 |
| `photo.filename exists` | T8, T9 | T6 |
| `not valid_photos` | T6 | T8, T9 |
| `len(valid_photos) > 3` | T7 | T8, T9 |

The short-circuit combinations where the second condition is evaluated while the first object does not exist are infeasible.

### Loop Coverage

The method contains one loop:

- **L1:** `for photo in valid_photos`

| Iterations | Case | Covered by |
|-----------|------|------------|
| 0 | no valid photos | T6 |
| 1 | one valid photo | T8 |
| N ≥ 2 | multiple valid photos | T9 |


### Path Coverage

Full path coverage is not fully feasible because the method contains several validation branches and a loop over uploaded photos.  
The number of possible paths grows with the number of photos and with the combinations of invalid inputs.

Therefore, the proposed suite focuses on node, edge, condition, and loop coverage, while path coverage is approximated through representative validation paths and successful creation paths.

### Minimal Suite Test

The following tests provide the highest feasible structural coverage:

- **T1** — malformed category id → raises `ValidationError`
- **T2** — inactive category → raises `ValidationError`
- **T3** — missing title → raises `ValidationError`
- **T4** — missing latitude → raises `ValidationError`
- **T5** — invalid coordinate value → raises `ValidationError`
- **T6** — no valid photos → raises `ValidationError`
- **T7** — more than 3 valid photos → raises `ValidationError`
- **T8** — valid input with 1 valid photo → one photo is stored, status history is added, commit is called, created report is returned
- **T9** — valid input with 2 valid photos → loop executes multiple times, both photos are stored, commit is called, created report is returned

| Criterion | Tests | Coverage |
|-----------|-------|----------|
| Structural lower bound | Any one failure test + T8 or T9 | 2 output categories |
| Node coverage | T1–T9 | 100% feasible |
| Edge coverage | T1–T9 | 100% feasible |
| Condition coverage | T1–T9 | High feasible coverage |
| Loop coverage | T6, T8, T9 | 0, 1, and N iterations |
| Path coverage | T1–T9 | Approximated |

## 2 `MessagingService._resolve_recipient`

### Control Flow Graph

- ![Control Flow Graph](../../data/img/resolve_recipient_cfg.png)

### Atomic Conditions

The method contains three decision points:

| ID | Decision Node | Atomic Conditions |
|----|--------------|-------------------|
| C1 | `sender.role in {ADMIN, OPERATOR}?` | Single condition  |
| C2 | `message.sender and message.sender.role in {ADMIN, OPERATOR}?` | a: `message.sender` is not None — b: `message.sender.role in {ADMIN, OPERATOR}` |
| C3 | `event.changed_by and event.changed_by.role in {ADMIN, OPERATOR}?` | a: `event.changed_by` is not None — b: `event.changed_by.role in {ADMIN, OPERATOR}` |

For C2 and C3 if sub-condition **a** is False, sub-condition **b** is never evaluated. This makes the combination (F, T) **unfeasible** for both C2 and C3.

### Structural Lower Bound

The graph has **10 nodes**, **11 edges**, **4 terminal nodes** (`return reporter`, `return message.sender`, `return event.changed_by`, `return None`), and **2 loops** (message loop, event loop).

### Node Coverage

**Objective:** every node in the CFG must be visited at least once.

**Minimum tests required: 4** (one per terminal node).

| Test | Path |
|------|------|
| T1 | sender is ADMIN → return reporter |
| T2 | sender not valid → first message has valid sender → return message.sender |
| T3 | sender not valid → message fails check → no more messages → first event has valid changed_by → return event.changed_by |
| T4 | sender not valid → no messages → event fails check → no more events → return None |

### Edge Coverage

**Objective:** every edge (branch) in the CFG must be traversed at least once.

**Minimum tests required: 4 (same as node coverage)**

### Condition Coverage

**Objective:** every feasible combination of truth values for each sub-condition in compound decisions must be tested (Multiple Condition Coverage).

**C2 — `message.sender AND message.sender.role in {ADMIN, OPERATOR}`:**

| a (sender exists) | b (role valid) | Feasible? |
|---|---|---|
| F | — (short-circuit) | Yes |
| T | F | Yes |
| T | T | Yes |
| F | T | No  |

**C3 — `event.changed_by AND event.changed_by.role in {ADMIN, OPERATOR}`:**

| a (changed_by exists) | b (role valid) | Feasible? |
|---|---|---|
| F | — (short-circuit) | Yes |
| T | F | Yes |
| T | T | Yes |
| F | T | No |

**6 feasible combinations in total,** This gives an MCC coverage of **4/6 = 66.7%** with edge tests alone. The 4 edge coverage tests (T1–T4) already cover 4 out of 6 combinations. The missing combinations to test are (F, —) for both C2 and C3. 

### Loop Coverage

**Objective:** a simplification of path coverage. For each loop, three iteration counts are tested: 0 (loop body never executed), 1 (loop body executed once), and N ≥ 2 (loop body executed multiple times).

The CFG contains two loops:

- **L1:** message loop (`next message in reversed(messages)?`)
- **L2:** event loop (`next event in reversed(history)?`)

| Iterations | L1 | L2 |
|-----------|----|----|
| 0 | no messages | no events |
| 1 | one message (fails) | one event (fails) |
| N (≥2) | multiple messages (all fail) | multiple events (all fail) |

### Path Coverage

**Objective:** every distinct execution path through the CFG must be exercised.

Full path coverage is **not feasible** in this method due to the presence of two loops. Loops cause a combinatorial explosion in the number of paths, making exhaustive path coverage impractical. Loop coverage is used as a simplification.

### Minimal Suite Test

The following **6 tests** achieve **100% node, edge, MCC, and loop coverage** (full path coverage is not feasible due to loops):

**T1** — sender is ADMIN → return reporter

**T2** — sender not valid → first message has valid sender → return message.sender

**T3** — sender not valid → message has sender but role is USER → loop back → no more messages → first event has valid changed_by → return event.changed_by

**T4** — sender not valid → no messages → event has changed_by but role is USER → loop back → no more events → return None

**T5** — sender not valid → N messages all fail (one with no sender, one with role USER) → no more messages → N events all fail (one with no changed_by, one with role USER) → no more events → return None

**T6** — sender not valid → no messages → no events → return None

| Criterion | Tests | Coverage |
|-----------|-------|---------|
| Node coverage (10 nodes) | T1–T4 | 100% |
| Edge coverage (11 edges) | T1–T4 | 100% |
| MCC (6 feasible combinations) | T1–T4 | 66.7% |
| Path coverage | Not feasible (combinatorial explosion due to loops) | N/A |
| Loop coverage (0, 1, N for L1 and L2) | T4+T6 (0), T3+T4 (1), T5 (N) | 100% |

## 3 `NotificationService.notify_status_change`

### Control Flow Graph

- ![](../../data/img/notify_status_change_cfg.png)

Nodes (named to simplify later references):

- **N1** — `seen = set()`
- **N2** — loop header: next `recipient` in `recipients`?
- **N3** — decision: `recipient is None or recipient.id in seen`? (C1)
- **N4** — `continue` (skip current recipient)
- **N5** — `seen.add(recipient.id)`
- **N6** — `self.create_notification(recipient, NotificationType.STATUS_CHANGE, ..., report=report)`
- **N7** — implicit return when the loop is exhausted

### Atomic Conditions

The method contains a single compound decision point. Because C1 is an `OR` over two sub-conditions, the second sub-condition is short-circuited whenever the first one is `True`.

| ID | Decision Node | Atomic Conditions |
|----|--------------|-------------------|
| C1 | `recipient is None or recipient.id in seen`? | a: `recipient is None` — b: `recipient.id in seen` |

For C1 the combination (a=True, b=True/False) is **infeasible**: when sub-condition `a` is True, sub-condition `b` is never evaluated (and could not be: dereferencing `.id` on `None` would raise). The three feasible combinations are (T, —), (F, T) and (F, F).

### Structural Lower Bound

The graph has **7 nodes**, **8 edges**, **1 terminal node** (the implicit return after the loop), and **1 loop** (the `for recipient in recipients` loop, **L1**).

The method has only two output categories:

- the loop terminates with at least one `create_notification` call dispatched;
- the loop terminates with no `create_notification` call dispatched (empty list, only `None` recipients, or only duplicates after the first call).

Because the method does not raise and returns `None` in every case, the structural lower bound based on output categories is **2**: one test that triggers at least one notification and one test that does not.

### Node Coverage

**Objective:** every node in the CFG must be visited at least once.

**Minimum tests required: 2.** A test exercising the (F, F) path of C1 visits N1, N2, N3, N5, N6 and the loop-back edge to N2; combined with any test that enters the C1=True branch (visiting N4) and a test that exits the loop without entering it (visiting N7 directly), every node is reached. In the proposed suite, T2 (or T4) covers N4, T3 covers N5–N6, and T1 covers the empty-loop exit at N7.

| Test | Path |
|------|------|
| T1 | N1 → N2(False) → N7 |
| T2 | N1 → N2(True) → N3(True via C1a) → N4 → N2(False) → N7 |
| T3 | N1 → N2(True) → N3(False) → N5 → N6 → N2(False) → N7 |
| T4 | N1 → N2(True) → N3(False) → N5 → N6 → N2(True) → N3(True via C1b) → N4 → N2(False) → N7 |
| T5 | N1 → N2 → N3(True via C1a) → N4 → N2 → N3(False) → N5 → N6 → N2 → N3(True via C1a) → N4 → N2 → N3(False) → N5 → N6 → N2 → N3(True via C1b) → N4 → N2(False) → N7 |

### Edge Coverage

**Objective:** every edge (branch) in the CFG must be traversed at least once.

**Minimum tests required: 2 (same as node coverage).** The 8 edges are: N1→N2, N2(True)→N3, N2(False)→N7, N3(True)→N4, N3(False)→N5, N4→N2, N5→N6, N6→N2. Tests T1, T2 and T3 already traverse all 8 edges; T4 and T5 are added to satisfy MCC and loop coverage.

### Condition Coverage

**Objective:** every feasible combination of truth values for each sub-condition in compound decisions must be tested (Multiple Condition Coverage).

**C1 — `recipient is None OR recipient.id in seen`:**

| a (`recipient is None`) | b (`recipient.id in seen`) | Feasible? | Covered by |
|---|---|---|---|
| T | — (short-circuited) | Yes | T2, T5 |
| F | T | Yes | T4, T5 |
| F | F | Yes | T3, T4, T5 |
| T | T/F | No (short-circuit prevents `.id` evaluation) | — |

There are **3 feasible combinations**, and the suite covers all of them, giving an MCC coverage of **3/3 = 100%**.

### Loop Coverage

**Objective:** for the single loop (L1 — recipient loop), test 0, 1, and N ≥ 2 iterations.

| Iterations | L1 case | Covered by |
|-----------|---------|-----------|
| 0 | empty `recipients` list | T1 |
| 1 | exactly one recipient (skipped or processed) | T2, T3 |
| N (≥ 2) | multiple recipients with mixed outcomes | T4 (2 iters), T5 (5 iters) |

Loop coverage is satisfied by T1 + (T2 or T3) + (T4 or T5).

### Path Coverage

**Full path coverage is not feasible** because of L1: each iteration can independently take the C1=True branch (with sub-cause C1a or C1b) or the C1=False branch, so the number of distinct paths grows combinatorially with the length of `recipients`. Loop coverage is used as a simplification.

### Minimal Suite Test

The following **5 tests** achieve 100% node, edge, MCC and loop coverage. `service.create_notification` is mocked in every test so that structural assertions (call counts, call arguments) can be checked without depending on the unimplemented helper.

- **T1** — empty `recipients` list → loop never entered; `create_notification` is never called.
- **T2** — `recipients = [None]` → C1a=True (short-circuit), N4 reached, no notification dispatched.
- **T3** — `recipients = [user1]` → C1=False, N5 + N6 reached; `create_notification` called exactly once with `NotificationType.STATUS_CHANGE`, the title `"Report #<id> status updated"`, the supplied body, and `report=report`.
- **T4** — `recipients = [user1, user1]` → first iteration takes (F, F), the second iteration takes (F, T) via the duplicate-id branch; `create_notification` called exactly once.
- **T5** — `recipients = [None, user1, None, user2, user1]` → 5 iterations exercising every feasible C1 outcome (None, distinct, None, distinct, duplicate); `create_notification` called exactly twice, once for `user1` and once for `user2`, in order.

| Criterion | Minimum tests required | Tests used | Coverage |
|-----------|----------------------|------------|----------|
| Structural lower bound (2 output categories) | 2 (any pair across the two categories) | T1–T5 | 2/2 |
| Node coverage (7 nodes) | 2 | T1–T5 | 100% |
| Edge coverage (8 edges) | 2 | T1–T5 | 100% |
| MCC (3 feasible combinations of C1) | 3 (T2, T3, T4) | T1–T5 | 100% |
| Loop coverage (0, 1, N for L1) | 3 (T1, T2/T3, T4/T5) | T1–T5 | 100% |
| Path coverage | Not feasible (combinatorial explosion due to loop) | N/A | N/A |


## 4 `NotificationService.count_unread_message_notifications_by_report`

### Control Flow Graph

![](../../data/img/notif_count.png)

Nodes(naming them to simplify refering to them later on):
- **N1** — call `list_unread_message_notifications(user_id=user_id)`
- **N2** — initialise `counts = {}`
- **N3** — loop condition: next `notification` in `notifications`?
- **N4** — decision: `notification.report_id is None`? (C1)
- **N5** — `continue` (skip notification)
- **N6** — `counts[report_id] = counts.get(report_id, 0) + 1`
- **N7** — `return counts`


### Atomic Conditions
The method contains one decision point:
 
| ID | Decision Node | Atomic Conditions |
|----|--------------|-------------------|
| C1 | `notification.report_id is None`? | Single condition |

(the loop implicitly also has a condition, we loop over the notifications, we refer to it as L1 below)
 

### Structural Lower Bound

The graph has **7 nodes**, **8 edges**, **1 terminal node** (`return counts`), and **1 loop** (notification loop).

### Node Coverage
 
**Objective:** every node in the CFG must be visited at least once.
 
**Minimum tests required: 1.** A single test with multiple mixed notifications (some with `report_id=None`, some with a valid `report_id`) visits all 7 nodes in one pass.
 
| Test | Path |
|------|------|
| T3 | N1 → N2 → N3(True) → N4(True) → N5 → N3(True) → N4(False) → N6 → N3(False) → N7 |


### Edge Coverage

**Objective:** every edge (branch) in the CFG must be traversed at least once.
 
**Minimum tests required: 1** (same as node coverage — T3 traverses all 8 edges).
 
### Condition Coverage
 
**Objective:** every feasible combination of truth values for each atomic condition (Multiple Condition Coverage).
 
C1 has a single sub-condition, so there are exactly 2 feasible combinations:
 
**C1 — `notification.report_id is None`:**
 
| a (`report_id is None`) | Feasible? | Covered by |
|-------------------------|-----------|------------|
| True | Yes | T3 |
| False | Yes | T3 |
 
**Minimum tests required: 1.** T3 alone achieves MCC coverage = **2/2 = 100%**.

 (if we consider the loop as a condition as well, this test covers both possibilities as well: there is a next notification and at one point it is false, there is no next one)

### Loop Coverage

**Objective:** for the single loop (L1 — notification loop), test 0, 1, and N ≥ 2 iterations.
 
| Iterations | L1 | Covered by |
|------------|-----|-----------|
| 0 | no notifications returned | T1 |
| 1 | one notification, valid `report_id` | T2 |
| N (≥ 2) | multiple notifications, mixed `report_id` values | T3 |
 
Loop coverage requires all three tests.

### Path Coverage

**Full path coverage is not feasible** due to the presence of L1. Each iteration of the loop can independently take the C1=True or C1=False branch, producing a combinatorial explosion in the number of distinct paths as the number of iterations grows. Loop coverage is used as a simplification.

### Minimal Suite Test

The following **3 tests** achieve 100% node, edge, MCC, and loop coverage. T3 alone is sufficient for node, edge, and MCC coverage; T1 and T2 are added exclusively to satisfy loop coverage (0 and 1 iterations).

 
- **T1** — no notifications → empty dict, loop never entered
- **T2** — one notification with valid `report_id` → loop enters once, N6 reached
- **T3** — multiple notifications mixing `report_id=None` and valid `report_id` (including duplicates) → all nodes and edges covered, accumulation verified

| Criterion | Minimum tests required | Tests used | Coverage |
|-----------|----------------------|------------|----------|
| Node coverage (7 nodes) | 1 (T3) | T1–T3 | 100% |
| Edge coverage (8 edges) | 1 (T3) | T1–T3 | 100% |
| MCC (2 feasible combinations) | 1 (T3) | T1–T3 | 100% |
| Path coverage | Not feasible (combinatorial explosion due to loop) | N/A | N/A |
| Loop coverage (0, 1, N for L1) | 3 (T1, T2, T3) | T1–T3 | 100% |
 

## 5 `UserService.update_user`

### Control Flow Graph

![](../../data/img/update_user_cfg.png)

### Atomic Conditions

| ID | Atomic condition | Meaning |
| :-- | :-- | :-- |
| C1 | `"username" in payload` | payload includes a username update |
| C2 | `payload["username"] != user.username` | new username differs from current username |
| C3 | `existing_username_user is not None` | another user with that username exists |
| C4 | `existing_username_user.id != user.id` | found username belongs to a different user |
| C5 | `"email" in payload` | payload includes an email update |
| C6 | `payload["email"] != user.email` | new email differs from current email |
| C7 | `existing_email_user is not None` | another user with that email exists |
| C8 | `existing_email_user.id != user.id` | found email belongs to a different user |
| C9 | `"role" in payload` | payload includes a role update |
| C10 | `"category_id" in payload` | payload includes a category update |
| C11 | `category is not None` | resolved category exists |
| C12 | `"is_active" in payload` | payload includes an active flag update |
| C13 | `"email_notifications_enabled" in payload` | payload includes an email notification flag update |

### Structural Lower Bound

There are no loops in this method, but there are several independent branches. A practical lower bound for strong structural coverage is **5 tests**, because the suite must cover:

- the normal successful path,
- the duplicate-username exception path,
- the duplicate-email exception path,
- the role parsing plus valid category resolution path,
- the category resolution path where no category is found.

### Node Coverage

To achieve 100% node coverage, the suite must exercise:

- the normal update path,
- the username conflict branch,
- the email conflict branch,
- the role parsing branch,
- the category resolution branch with both successful and missing category resolution.

This is achieved by the proposed suite **WU1–WU5**.

### Edge Coverage

To achieve 100% edge coverage, the suite must traverse both true and false outcomes of the relevant decisions:

- username present / not present,
- username changed / unchanged,
- duplicate username detected / not detected,
- email present / not present,
- email changed / unchanged,
- duplicate email detected / not detected,
- role present / not present,
- category present / not present,
- category found / not found,
- `is_active` present / not present,
- `email_notifications_enabled` present / not present.

The proposed suite **WU1–WU5** covers these meaningful branch alternatives.

### Condition Coverage

| Condition(s) covered | Covered by |
| :-- | :-- |
| C1=true, C2=true, C3=false | WU1 |
| C1=true, C2=true, C3=true, C4=true | WU2 |
| C1=false | WU3, WU4, WU5 |
| C5=true, C6=true, C7=false | WU1 |
| C5=true, C6=true, C7=true, C8=true | WU3 |
| C5=false | WU2, WU4, WU5 |
| C9=true | WU4 |
| C9=false | WU1, WU2, WU3, WU5 |
| C10=true, C11=true | WU4 |
| C10=true, C11=false | WU5 |
| C10=false | WU1, WU2, WU3 |
| C12=true, C13=true | WU1 |
| C12=false, C13=false | WU2, WU3, WU4, WU5 |

This is sufficient for full simple condition coverage.

### Loop Coverage

Not applicable, because `update_user` contains no loops.

### Path Coverage

Full path coverage is feasible because there are no loops, but the number of paths grows due to the independent optional branches in `payload`. The relevant execution paths are:

- **P1**: successful update with trimming and boolean flag conversion,
- **P2**: duplicate username detected, `ValidationError` raised,
- **P3**: duplicate email detected, `ValidationError` raised,
- **P4**: role provided, parsed, and category resolved successfully,
- **P5**: category provided, resolution returns `None`, so `category_id` becomes `None`.

These paths are covered by the proposed suite.

### Minimal Suite Test

| Test ID | Purpose |
| :------ | :------ |
| **WU1** | successful update of textual fields and boolean flags |
| **WU2** | duplicate username raises `ValidationError` |
| **WU3** | duplicate email raises `ValidationError` |
| **WU4** | role is parsed and category is resolved successfully |
| **WU5** | category resolution returns `None` |

The suite **WU1–WU5** provides full node coverage, full edge coverage, full simple condition coverage, no loop coverage requirement, and strong path coverage over the meaningful execution paths of the method.

