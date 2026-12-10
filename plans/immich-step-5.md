# Step 5 — Deployment preparation

## 2026-12-10 prerequisite check

At checkpoint `3232ec4`, step 5 was waiting at the [root filesystem prerequisite](immich.md#local-filesystem-prerequisite-before-step-5).
The last completed checkpoint on main is `204009a` (step 4).
The K3s node reported Ready and 101049368 Ki of ephemeral-storage capacity
(96.4 GiB). At that checkpoint there was no completion evidence for the increase.
This read-only inspection made no changes to storage or workloads.

The owner subsequently authorized the [completed maintenance](immich-root-growth.md).
The storage prerequisite passed. Deployment preparation is pending.
