---
name: prove-algorithm
description: "Check whether a correctness proof still holds. Prove termination or find a counterexample for an algorithm."
when_to_use: "Start before answering proof questions, including short pseudocode. Examples include 'can we close this proof?', new callers, changed bounds, wraparound and unsat results. Skip routine tests and explanations."
---

# Prove or refute one claim

Unless the user asks for a fix, leave product files unchanged.

1. State the claim, legal inputs and expected result. Cite the revision or supplied pseudocode. Trace assumptions to the contract and callers.
2. For an existing proof, try to replay it first. Compare callers, branches, arithmetic and writers since the proved revision. Keep that revision until the proof and negative control pass again.
3. Try boundaries, duplicates, overflow or reordered writes. For a counterexample, give the input and the actual and required results. When possible, replay the smallest failure on the code. Keep any narrower claim separate.
4. Choose the simplest complete argument. For loops, prove the invariant initially and after each step. Derive the result at exit and prove termination. To show a cycle, trace a reachable state until that full state repeats with the same future. One backward step is insufficient. For recursion, prove the base cases and a well-founded decrease. For concurrency, identify writers and justify atomic steps.
5. For machine proofs, map the model to source lines, arithmetic and errors. Use available tools. Check that the assumptions admit an input. Ask the solver for a violation and inspect witnesses. A timeout or unknown leaves the claim open. For proof assistants, build the exact theorem and inspect axioms and admitted steps.
6. For an executable check, try a concrete fault in a disposable copy. Require the intended failure. Restore and rerun. Record the version, command and result. If execution is unavailable, give the control as a plan. Never invent output.

Report each verdict with its scope, assumptions, argument or witness and gaps. Distinguish implementation proofs, model proofs, bounded searches and samples.
