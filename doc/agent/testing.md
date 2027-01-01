# Keep tests that protect users

Before adding a test, finish the sentence “If this breaks, someone could …”. Name a plausible failure and the evidence that would distinguish a correct result. If another check already catches it reliably at the same cost, extend that check or leave it alone.

## Choose the smallest useful check

| Risk | Useful evidence | Waste to avoid |
| --- | --- | --- |
| Empty data shown as 0% missing | A focused calculation test that distinguishes zero rows from zero missing values | One test per field assignment |
| A source changes a field or returns a restricted response | A small example response with known expected behavior, including the unavailable state | Checking only that a parser was called |
| Switching splits leaves a stale chart | One workflow that changes the split while the first request finishes late | Repeating the same assertion in every screen component |
| A download exceeds its limit | Show that reading stops, partial results are labeled and files are released | Checking that a setting exists |
| A chart label misleads users | Ask someone to interpret a sampled result without hints | Comparing an entire page to saved text after every wording edit |

Use a unit test for an isolated rule with meaningful edge cases. Use a test covering connected parts when the risk lies between them. Use a full user journey sparingly. Record a manual observation for problems automation cannot judge well.

Keep examples small, deterministic and permitted. Prefer invented data with hand-checked answers. Avoid live credentials, real private rows, paid calls and dependence on the public internet in routine review. A syntax check or a coverage percentage alone cannot establish correctness.

## Remove unnecessary tests

1. Read the assertion and identify the behavior it protects. Check earlier bugs, related tests and any release requirement. A passing test can still protect a serious failure.
2. Delete tests that only assert imports, syntax, constants, trivial accessors, mocked answers or obsolete behavior when they protect no current rule. Combine duplicates while keeping distinct failure cases.
3. If an important rule is covered only by a weak test, replace it with a meaningful one. Where practical, show the check catches a known wrong answer before accepting the fix.
4. Run the remaining affected checks and record what was removed, why it added no protection and what still covers the risk. Investigate unexplained failures. Never delete a test simply to pass review.

No minimum test count, fixed coverage target or unit test per file is required.
