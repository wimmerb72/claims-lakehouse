# Code review

Reviews are against [STANDARDS.md](STANDARDS.md). The reviewer returns findings and the author makes the fixes, so the knowledge stays with the person who wrote the code.

## Look for, in this order

1. **Wrong data:** grain changes, joins that add or drop rows, filters in the wrong layer.
2. **Rerun safety:** what happens if this runs twice, or fails halfway.
3. **Keys:** duplicates, NULLs, renumbered dimension members.
4. **Checks:** would a reconcile test catch this if it broke?
5. **Standards:** naming, types, control table changes.
6. **Readability:** could someone else fix this during a failed run?

## Writing findings

- Say what breaks and with which input.
- Mark each finding as must fix or suggestion.
- A decision to leave something as is goes in [DECISIONS.md](DECISIONS.md).
