# Lean issue #17326 — reconciliation, 2026-12-27

**Status: HELD. Nothing was posted. Recommendation: do not post the draft in `001A-R2/UPSTREAM_DRAFT.md`.**

| Fact | Source |
|---|---|
| #17326 reports that `leanexport` exits 0 when a requested declaration is missing | [issue](https://github.com/leanprover/lean4/issues/17326) |
| It was corrected by [#17330](https://github.com/leanprover/lean4/pull/17330), merged into `master` as `1b8f658b14a9f4cb57a01437faaa740adeed4efe` on 2026-12-19 | Lean's Git history, read 2026-12-27 |
| The newest published tag is v4.38.0-rc2. Whether a backport to v4.38.0 is planned was not established | tag list, read 2026-12-27 |
| That a checker accepts an empty export is already discussed in public by other projects | web search, 2026-12-27 |

The issue and pull request pages could not be opened in this session, only their search excerpts and the Git history. That the issue is closed is therefore inferred from "Fixes #17326" and the merge.

## Against our evidence

- The main point of the draft, a missing declaration with exit 0, is settled upstream.
- What remains is that `leanchecker --from-export` and Nanoda accept empty, header-only and line-cut exports of Lean 4.36.0 with exit 0. That comes from T1, which is **optional, passed in the developer run and was BLOCKED on the VPS**. It is not part of the accepted evidence.
- It can be read as intended behaviour: a checker checks what it is given. Our own remedy is to require the target by name, kind and statement, as R3 does.

## If it is taken up again

Read the issue page first. Run T1 independently (`PROBE=1`). Test a Lean version that contains #17330. Then decide whether a separate, short request for a "required theorem" option is useful. Posting needs the owner's explicit release.

Our pin, v4.36.0, does not contain the correction.
