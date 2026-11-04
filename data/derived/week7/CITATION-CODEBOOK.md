# Citation labels

A domain is counted only when it sits inside a `<ref>` or a citation template. A bare URL in the prose does not count. An archive snapshot counts as the site it saved, not as the archive.

Order, first match wins:

1. The hand table in `src/citations.py` (`DOMAIN_COUNTRY`). A parent matches only on a dot, so `pratidintime.com` is not `time.com`.
2. Non-outlets: platforms, archives, and government hosts (`.gov`, `.gov.in`, `.nic.in`, `.gov.pk`), unless step 1 already named the outlet. These are `NON_OUTLET`. They are not unlabeled news.
3. An optional Wikidata map (`official website` P856 to country code P297). `IN` and `PK` stay themselves. Any other country is `INTL`. Wikidata does not override the hand table.
4. A country-code ending: `.in` is `IN`, `.pk` is `PK`. A short list of other country endings (`.uk`, `.fr`, `.de`, and the rest in `CCTLD`) is `INTL`. `.com`, `.org`, `.io`, and `.ai` are not country labels.
5. Anything left is `UNK`.

The nationality matrix is published only when `UNK` is under 20% of IN + PK + INTL + UNK. `NON_OUTLET` is outside that share. The same counts are also reported three ways: leftover `UNK` treated as Indian, as Pakistani, and dropped.

Hindi and Urdu domains present on the first save are `imported`. Domains that appear later are `added`. English compares the last text before 22 April 2025 with the last text inside 22 April–30 June 2025.

## Labels added 4 November 2026

These domains were added to the hand table or the non-outlet list on that date, from the most common unlabeled names. They have not been checked against a second source. `newindianexpress.com`, `abplive.com`, `news.abplive.com`, and `fortuneindia.com` are marked IN. `aaj.tv` and `urdupoint.com` are marked PK. `trt.global`, `middleeasteye.net`, `iiss.org`, `stimson.org`, `defence-ua.com`, `tbsnews.net`, `timesofisrael.com`, `euronews.com`, `rferl.org`, `atlanticcouncil.org`, `nzz.ch`, `arab.news`, `themedialine.org`, `caliber.az`, and `amu.tv` are marked INTL. `un.org`, `msn.com`, `tandfonline.com`, and `brillonline.com` are non-outlets, as is any host containing `.gov.` or ending in `.edu` or `.mil`.
