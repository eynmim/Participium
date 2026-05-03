## 1 `ReportService.create_report`

### Control Flow Graph

- ![](../data/img/xxx.xxx)

### Atomic Conditions

### Structural Lower Bound

### Node Coverage

### Edge Coverage

### Condition Coverage

### Loop Coverage

### Path Coverage

### Minimal Suite Test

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

- ![](../data/img/xxx.xxx)

### Atomic Conditions

### Structural Lower Bound

### Node Coverage

### Edge Coverage

### Condition Coverage

### Loop Coverage

### Path Coverage

### Minimal Suite Test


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

- ![](../data/img/xxx.xxx)

### Atomic Conditions

### Structural Lower Bound

### Node Coverage

### Edge Coverage

### Condition Coverage

### Loop Coverage

### Path Coverage

### Minimal Suite Test

