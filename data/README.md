# Source-only gift database

`gifts.sqlite` is rebuilt from external captures and explicit user confirmations. The rebuild does not import `src/gifts.ts`, `src/item-order.ts`, or any prior app compilation.

## Current database

- 64 characters and 127 canonical gifts, drawn from source rows and manual confirmations.
- 7 external sources: Altema, Dork, Game8 JP, Raider King, Redfreshet, Rodinia, and Yuphas Temple. The direct in-game confirmation ledger is stored as a separate eighth source.
- 16,054 source rows across the seven external sources; all source labels, lower tiers, statuses, and available scores are retained.
- 70 active manual confirmations: 49 Really Liked, 3 Loved, and 18 Liked.
- 3,518 compiled high-tier candidates and their outcomes: 2,618 verified and 900 unverified. Outcomes are 696 verified Loved, 1,856 verified Really Liked, 66 verified Liked, 104 unverified Loved, 396 unverified Really Liked, 285 unverified Liked, 99 unverified Neutral, and 16 unverified Disliked.
- 448 higher-tier candidates resolve to a lower tier by source-tier majority, agreement among at least two independent sources, or a one-to-one positive/lower conflict. Those lower-tier sources are listed in `eligible_sources`; higher-tier outliers are omitted.
- 69 multi-source explicit Loved claims are protected from tier-capped downgrades. Ten are Rodinia's conflicts with existing Loved claims; the other 59 were already affected by the same capped-tier pattern before Rodinia was added. The full set is in [`loved-protection-audit.csv`](../src/research/gift-sources/2026-12-14/loved-protection-audit.csv).
- Direct user confirmations override source votes. Otherwise each eligible independent source gets one vote per pair. A uniquely most-supported exact tier wins; lower-tier results require at least two sources, except that a one-to-one positive/lower conflict resolves to the lower tier, which remains unverified. Ties retain the prior conservative resolution, including Really Liked for Loved/Really Liked ties. Sources without an eligible Loved mapping are tier-capped: their strongest positive label is recorded as Really Liked, but it cannot downgrade a strict majority of Loved-capable sources. Lower-tier-only source pairs are still excluded from the high-tier candidate list.

The app reads its Loved and Really Liked lists from a generated TypeScript export of the consolidated SQLite `reactions` table. The export is regenerated as part of every production build; `src/gifts.ts` retains the roster and automatic-recruitment notes, not gift reaction assignments.

## Source and manual data

- [`schema.sql`](schema.sql) defines `characters`, `gifts`, `data_sources`, `source_tier_mappings`, raw and normalized source reaction tables, `manual_confirmations`, and the consolidated `reactions` table.
- [`item-rarities.csv`](item-rarities.csv) records visible gift icon rarity: plain icons are Common, sparkle icons are Common/Uncommon (the screenshots do not distinguish Uncommon from Rare), and gifts absent from the screenshots are Unknown.
- Yuphas Temple's current capture has 3,473 assignments. Its 512 explicit Part III rows are retained with `source_context=Part III` and excluded from this Part I compilation; Part I/II and unmarked rows remain eligible.
- [`manual-confirmations.csv`](manual-confirmations.csv) contains only active direct user reports. Retracted confirmations and statements that merely rule out the top two tiers are not entered as reactions. The 18 direct Liked records remain in this ledger and suppress any conflicting top-tier source compilation for the same pair.
- [`source-tier-mappings.csv`](source-tier-mappings.csv) documents source label mappings. Known mapped tiers can support tier consensus; Unknown and source statuses marked Suspected or Not known do not count.
- [`gift-name-aliases.csv`](gift-name-aliases.csv) maps alternate source spellings to canonical gift names. In particular, `Bagua Divination Set` is normalized to `Divination Bagua`.
- The Game8 US transcription is not included as a source. It informed the Japanese label crosswalk only. Japanese Game8's `気に入った` maps to Really Liked (472 of 475 shared pairs were US Really Liked). `とても気に入った` also maps conservatively to Really Liked because the shared pairs split nearly evenly between US Loved (64) and Really Liked (68). Altema's `大好き` maps conservatively to Really Liked (376 of 430 shared pairs were US Really Liked); its lower `好き` tier maps to Liked and can support a lower-tier consensus.
- Dork is imported from the user-supplied [`source snapshot`](../src/research/gift-sources/2026-11-21/dork.csv). Its 8,064 extracted rows cover 126 gifts. Confirmed, Consistent, and Inferred rows count as one Dork source. Suspected and Not known rows are retained but do not count as corroboration. Peter Part 3 rows retain their context and are excluded from the character-wide consolidation.
- Rodinia is imported from the 2026-12-14 personal-playthrough capture. Its 397 mapped rows use a single `とても気に入ったようだ！` label, mapped conservatively to Really Liked. One Halvin label (`豪華料理大全`) has no canonical gift match and is recorded as unmapped in the source archive.
- Sources without an eligible Loved mapping are tier-capped. Currently Altema, Game8 JP, Redfreshet, and Rodinia are capped: their strongest positive label is recorded as Really Liked, but it does not establish that a pair is not Loved. Dork, Raider King, and Yuphas Temple are Loved-capable because each publishes an eligible Loved tier.

## Rebuild

1. Run `python3 data/extract_dork.py` to create the normalized Dork extract from the archived CSV.
2. Run `python3 data/import_data.py` to rebuild the database from external captures and manual confirmations only.
3. Run `python3 data/recalculate_confidence.py` to regenerate the `reactions` table and [`consolidated-reactions.csv`](consolidated-reactions.csv).

The consolidation counts distinct source names, so duplicate rows within one source do not increase corroboration. Direct confirmations override source votes. For each pair, a uniquely most-supported exact normalized tier is selected; ties use the prior conservative resolution, including Really Liked for Loved/Really Liked ties. A lower-tier result requires at least two independent sources, except that a one-to-one positive/lower conflict resolves to the lower tier, which remains unverified. A source without an eligible Loved mapping cannot downgrade a strict majority of Loved-capable sources: when at least two Loved-capable sources say Loved and more of them say Loved than Really Liked, the pair is verified Loved even if tier-capped Really Liked rows would otherwise tie or outnumber it. Single-source Loved claims still follow the ordinary tie rule, and lower-tier outcomes are unchanged. Selected lower-tier sources are listed in `eligible_sources`, and higher-tier outliers are omitted. Lower-tier-only pairs are not added to the high-tier gift compilation. Source omissions are not negative evidence.
