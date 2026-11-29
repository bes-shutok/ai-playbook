---
worth: yes
reason: The scheduler state write-lock helper acquires and releases the lock without error when called bare, so a malformed call mutates nothing while looking like a completed write.
where: scripts/scheduler_state_lock.py
added: 2026-11-29
seen: 1
level: symptom
---

# scheduler_state_write_lock silently no-ops when called outside a with-block

**Observed.** A call of the form `scheduler_state_write_lock(STATE, operation='...')` without a `with`-block acquires the lock, yields, and releases on garbage collection, mutating nothing and printing nothing; the caller believed the write happened.

**Expected.** The helper fails loud when used as a plain call: a generator-based context manager can detect non-started iteration and raise an instructive error naming the with-block reread-mutate-atomic-replace idiom, so the misuse cannot pass silently.

**Why it keeps happening.** The signature reads like a plain writer function; the write discipline lives in module prose and the maintenance modules, not in the helper's contract, so the misuse compiles and runs.

**Evidence.** Witnessed 2026-11-29: the first state write of the resumed authoring turn invoked the helper bare, acquired and released the lock, wrote nothing, and was caught only by the follow-up state read that found the scalars unchanged.

**Follow-up.** In a future touching plan: raise on bare call (assert context-manager entry in the generator before the yield), and mirror the with-block idiom example in the module docstring. Lean: one guard in an existing helper, no new machinery.
