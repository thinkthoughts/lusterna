# Publication drafts

**Prepared on 2026-12-27. Nothing here is published on any site, and no site repository was changed.**

| File | Goes to |
|---|---|
| `rlt-fro.research-entry.json` | `rlt-fro`: an entry in `research.json`; the matching homepage card is curated by hand |
| `rlt-fro.page-body.html` | `rlt-fro`: `RLT-CERT-LUSTERNA-001/index.html`, inside the usual page frame |
| `formalize.specification.json` | `formalize`: an entry in `specifications.json`; then run `build-specifications.py` |
| `focused-research.contribution.json`, `focused-research.feed-item.xml` | `focused-research`: `contributions.json` and `feed.xml`; the homepage card by hand |

Read against `rlt-fro` `cf4a52d`, `formalize` `bb4d02a` and `focused-research` `3037d84`.

## Decide before publishing

1. **The name.** All three sites already use RLT-CERT-001 for the DM3-lab study (RLT-CERT-001H, December 7). These drafts use `RLT-CERT-LUSTERNA-001` for the page, so that two studies do not share one identifier. The stage names stay 001A, R1, R2, R3.
2. **Timing.** R3 is a developer result. If the pages wait for its acceptance, one line changes.
3. **Links** point to the branch `rlt-cert-001a-r3`. Pin them to a commit when publishing.
4. **Certora's name** appears as the publisher of Lusterna, with a statement that no defect is claimed. No review by Certora has taken place.
