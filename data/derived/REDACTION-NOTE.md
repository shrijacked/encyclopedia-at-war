# Re-identification / redaction note (audit L13)

Editors are pseudonymised as `Editor_NNN`, but several **tracked** derived files carry
detail that can reverse the pseudonym when combined with the public API:

| File | Re-identifying content | Action |
|---|---|---|
| `claims/revert_check_100.json` | raw `rev_id`s (map to usernames via the API) | untrack; keep local |
| `claims/revert_agreement_100.json` | raw `rev_id`s | untrack; keep local |
| `claims/census_claim_matches.json` / `.csv` | `insert_revid` | untrack, or drop the revid column before tracking |
| `week6/week6_tenure.json` | exact `account_age_days`, `lifetime_editcount`, `preconflict_edits` per Editor | replaced by `week6_tenure_binned.json` (buckets); untrack the exact file |

`week6_tenure_binned.json` (buckets) is the safe-to-track version and is now written
alongside the original.

## Steps for the student (not run automatically — they rewrite git tracking)

These are destructive to git tracking, so they are left for you to run and commit:

```bash
# stop tracking the re-identifying files but keep them locally
git rm --cached data/derived/week6/week6_tenure.json \
                data/derived/claims/revert_check_100.json \
                data/derived/claims/revert_agreement_100.json \
                data/derived/claims/census_claim_matches.json \
                data/derived/claims/census_claim_matches.csv

# add to .gitignore
printf '%s\n' \
  'data/derived/week6/week6_tenure.json' \
  'data/derived/claims/revert_check_100.json' \
  'data/derived/claims/revert_agreement_100.json' \
  'data/derived/claims/census_claim_matches.json' \
  'data/derived/claims/census_claim_matches.csv' >> .gitignore
```

Also check whether the GitHub remote (`github.com/shrijacked/encyclopedia-at-war`) is
public. If it is, the files above are already in history and need history rewriting
(`git filter-repo`) or the repo made private, per the ethics protocol in docs/design/PROJECT.md §10.
