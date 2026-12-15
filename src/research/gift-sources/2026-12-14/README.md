# Rodinia gift reactions — 2026-12-14

Source: [Rodinia — 贈り物・好きなもの一覧](https://rodinia.blog.fc2.com/blog-entry-1158.html). The page displays a 2026-11-02 update date. The raw page is archived as [`rodinia-page.html`](rodinia-page.html).

## Capture

[`rodinia-reactions-mapped.csv`](rodinia-reactions-mapped.csv) contains 397 mapped character/gift pairs across 54 characters. Every row records the only reaction label the page publishes for its list: `とても気に入ったようだ！`. That label is mapped conservatively to **Really Liked** because Rodinia does not distinguish the app's two-arrow Loved tier.

[`rodinia-reactions-unmapped.csv`](rodinia-reactions-unmapped.csv) records one unresolved label:

- Halvin — `豪華料理大全`: no canonical gift match. The label is unique to Rodinia in the checked sources and does not appear in the canonical gift list or the Gamecap/AppMedia gift lists, so it is not imported.

The Japanese variant `東方の最高級紅茶` (Fianna) is mapped to **Eastern Tea Leaves**. Gamecap uses the same variant for the same canonical gift, and the canonical catalogue has only one Eastern tea gift. This adds a corroborating row, not a new pair.

## Consolidation effect

The 397 mapped rows break down against the pre-Rodinia database as 351 existing Really Liked pairs, 37 existing Loved pairs, 5 Neutral pairs, 1 Liked pair, and 3 new pairs.

- **New high-tier pair:** Leda — Red-Rose Bouquet → Really Liked, unverified.
- **New lower-tier pairs:** Io — Trader’s Handbook → Liked, verified (Altema and Dork already had lower-tier rows); Mu — Strong Seasonings → Neutral, unverified (Dork Neutral vs Rodinia Really Liked).
- **Existing Really Liked corroborations:** 351 pairs. Eleven currently unverified pairs gain Rodinia as a second eligible source and become verified: Buccar — Training Weights; Cai — Training Weights; Inyoni — Ahm Lu Cloth; Io — Imitation Medal; Leda — Ahm Lu Cloth; Leda — Black Tail Feathers; Leda — Full Sewing Kit; Lysander — Training Weights; Mikaela — Concentrated Garum; Simon — Eastern Board Game; Zarcone — Crimson Ghosh.
- **Neutral pairs upgraded to Really Liked:** 5. Dietrich — Coffee Pastries; Inyoni — Black Tail Feathers; Mu — Concentrated Garum; Mu — Niiza Garum; Mu — Smooth Garum. Each now has Rodinia plus an existing positive source against Dork’s Neutral row.
- **Loved pairs:** 36 verified multi-source Loved pairs remain Loved. Ten of them would have tied with Really Liked under the old rule and are protected by the global [multi-source explicit Loved rule](../../../GIFT_DATA_RESEARCH.md#multi-source-explicit-loved-protection-2026-12-14): Benditz — Eastern Board Game; Dante — Eastern Love Story; Fabio — Crimson Ghosh; Fianna — Tales of Adventure; Guzran — Crimson Ghosh; Jasmine — Dual Fish Knives; Lilian — Arrowhead Gem; Loretta — Candy Crystals; Ninae — Eastern Black Silk; Olympia — Ahm Lu Cloth. The other 26 already had a Loved plurality.
- **Loved pair resolved to Really Liked:** Peter — Odd Vegetable Seeds. Yuphas Temple’s unverified Loved claim and Rodinia’s Really Liked row form a one-to-one positive/positive tie; the ordinary conservative rule resolves it to Really Liked, verified with two sources.
- **Existing Liked pair:** Loretta — Coffee Pastries is a direct user Liked confirmation and remains Liked despite Rodinia’s Really Liked row.

Net Rodinia effect: **+6 new Really Liked claims, 0 new Loved claims**; Peter’s existing unverified Loved claim moves to Really Liked. The 59 other Really Liked → Loved changes in the same rebuild are the separate global policy correction, not Rodinia’s delta; they are listed in [`loved-protection-audit.csv`](loved-protection-audit.csv).

The source is imported by [`data/import_data.py`](../../../../data/import_data.py) and its tier mapping is in [`data/source-tier-mappings.csv`](../../../../data/source-tier-mappings.csv).
