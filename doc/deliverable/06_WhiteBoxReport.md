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

- ![](../data/img/xxx.xxx)

### Atomic Conditions

### Structural Lower Bound

### Node Coverage

### Edge Coverage

### Condition Coverage

### Loop Coverage

### Path Coverage

### Minimal Suite Test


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

