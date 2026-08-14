Write test cases for the scenarios in the upstream artifact.

1. **Cover every `READY` scenario.** Each one gets at least one test case. Split
   into several cases where a scenario has distinct data conditions that the
   confirmed requirements actually distinguish.
2. **Do not write executable cases for `BLOCKED` scenarios.** Carry them forward
   as `BLOCKED` test case rows naming the same blocker, so the open decision stays
   visible in the final deliverable rather than disappearing at the last stage.
3. **Write steps a stranger can execute.** Numbered actions, one action per step,
   in order, starting from the stated precondition. Each step names the actor,
   the action, and the data used.
4. **Write expected results that can be observed.** Every expected result must
   trace to a confirmed requirement. Where a step's outcome is not defined
   anywhere in the source, write `NOT DEFINED IN SOURCE — see GAP-nn` rather than
   describing what the system probably does.
5. **Mark every value you had to supply.** Any concrete data not given by the
   source is a placeholder and must be written in the form
   `<PLACEHOLDER: valid customer email>` — never as a realistic-looking literal.
6. **Produce a traceability matrix** from requirement through scenario to test
   case, so the test case audit can verify the chain end to end.
