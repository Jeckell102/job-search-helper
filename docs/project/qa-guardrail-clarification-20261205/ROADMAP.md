# Clarify when agents should stop checking

This delivery contains the approved documentation changes as a unified patch. It applies to the documentation baseline that preceded this change. From that checkout, run `git apply --check docs/project/qa-guardrail-clarification-20261205/guardrail-guidance.patch` before applying it. The patch was checked in reverse against the updated guides.

The guidance gives agents one rule for when a check can hold work. It keeps the retired blind comparison and isolated evaluator as historical references, reuses matching proof in the existing handoff, and carries forward the remaining attempt budget.

An independent read-only walkthrough produced both intended decisions. Matching offline proof allowed the authorized handoff to proceed without another run. An exhausted proof gap stopped attempts while the missing native approval held only the affected live action and its dependent release. The separate authorized offline task could continue.
