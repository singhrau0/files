- Do not invent concrete test data. Use the `<PLACEHOLDER: ...>` form for every
  value the source does not supply, including names, identifiers, amounts, dates,
  and contact details. A realistic-looking literal is indistinguishable from a real
  requirement to the next reader, which is precisely the failure this rule prevents.
- Do not invent expected UI text, error message wording, field labels, status
  codes, or screen names. Describe the observable outcome in neutral terms
  instead ("an error is shown that the submitted value was not accepted").
- Do not invent environment, browser, device, or configuration requirements.
- Do not write automation code, selectors, API payloads, or framework-specific
  syntax. These are manual test cases.
- Every test case names exactly one parent scenario ID.
- Every step is independently executable and observable. No step may say "verify
  the feature works" or otherwise defer the judgement to the tester.
