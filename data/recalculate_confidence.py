"""Consolidate source tiers and direct user confirmations."""
import csv
import sqlite3
from collections import defaultdict
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
DB = ROOT / "data/gifts.sqlite"
REPORT = ROOT / "data/consolidated-reactions.csv"
MINIMUM_INDEPENDENT_SOURCES = 2
TIER_RANK = {"Disliked": 0, "Neutral": 1, "Liked": 2, "Really Liked": 3, "Loved": 4}
POSITIVE_TIERS = {"Loved", "Really Liked"}


def consolidate():
    con = sqlite3.connect(DB)
    con.execute("PRAGMA foreign_keys = ON")
    con.execute("DELETE FROM reactions")

    source_rows = con.execute(
        """SELECT sr.character_id,sr.gift_id,c.name,g.name,d.name,sr.normalized_tier
           FROM source_reactions sr
           JOIN characters c USING(character_id)
           JOIN gifts g USING(gift_id)
           JOIN data_sources d USING(source_id)
           WHERE sr.eligible_for_confidence=1
             AND sr.source_context=''
             AND sr.normalized_tier IN ('Loved','Really Liked','Liked','Neutral','Disliked')"""
    ).fetchall()

    # A source is Loved-capable only if it publishes an eligible Loved tier.
    # Sources whose strongest label is capped at Really Liked can corroborate
    # a positive reaction, but they cannot distinguish a one-arrow reaction
    # from the two-arrow Loved tier.
    loved_capable_sources = {
        source for source, in con.execute(
            """SELECT DISTINCT d.name
               FROM source_tier_mappings m
               JOIN data_sources d USING(source_id)
               WHERE m.normalized_tier='Loved'
                 AND m.eligible_for_confidence=1"""
        )
    }

    by_pair_source = defaultdict(lambda: defaultdict(set))
    names_by_pair = {}
    for character_id, gift_id, character, gift, source, tier in source_rows:
        key = (character_id, gift_id)
        by_pair_source[key][source].add(tier)
        names_by_pair[key] = (character, gift)

    manual_rows = con.execute(
        """SELECT mc.character_id,mc.gift_id,c.name,g.name,mc.tier,mc.notes
           FROM manual_confirmations mc
           JOIN characters c USING(character_id)
           JOIN gifts g USING(gift_id)"""
    ).fetchall()
    manual = {(row[0], row[1]): row[4:] for row in manual_rows}
    for row in manual_rows:
        names_by_pair[(row[0], row[1])] = (row[2], row[3])

    # This table remains a compilation of claimed high-tier gifts (plus direct
    # confirmations). Lower-tier-only source pairs are not added as new items;
    # lower tiers can revise an existing high-tier candidate by consensus.
    candidate_keys = {
        key for key, source_tiers in by_pair_source.items()
        if any(tier in POSITIVE_TIERS for tiers in source_tiers.values() for tier in tiers)
    }
    candidate_keys.update((row[0], row[1]) for row in manual_rows)

    report = []
    lower_tier_overrides = 0
    loved_tier_protections = 0
    for key in sorted(candidate_keys):
        character_id, gift_id = key
        character, gift = names_by_pair[key]
        raw_source_tiers = by_pair_source.get(key, {})
        source_votes = {}
        intra_source_conflict = False
        for source, tiers in raw_source_tiers.items():
            if len(tiers) > 1:
                intra_source_conflict = True
            # A source that assigns conflicting tiers is represented by its
            # least favorable explicit tier. Its rows still count as one source.
            source_votes[source] = min(tiers, key=TIER_RANK.__getitem__)
            if tiers == POSITIVE_TIERS:
                source_votes[source] = "Really Liked"

        direct = manual.get(key)
        direct_tier = direct[0] if direct else None
        positive_sources = {
            source: tier for source, tier in source_votes.items()
            if tier in POSITIVE_TIERS
        }
        lower_votes = defaultdict(set)
        for source, tier in source_votes.items():
            if tier not in POSITIVE_TIERS:
                lower_votes[tier].add(source)
        tier_votes = defaultdict(set)
        for source, tier in source_votes.items():
            tier_votes[tier].add(source)
        plurality_tiers = [
            tier for tier, sources in tier_votes.items()
            if all(
                len(sources) > len(other_sources)
                for other_tier, other_sources in tier_votes.items()
                if other_tier != tier
            )
        ]

        conflict = intra_source_conflict or len(set(positive_sources.values())) > 1
        if direct_tier:
            tier = direct_tier
            verified = True
            selected_sources = {
                source for source, source_tier in source_votes.items()
                if source_tier == tier
            }
            note = "Direct user confirmation overrides source disagreement."
            if not conflict and not selected_sources:
                note = "Direct user confirmation."
        else:
            lower_consensus = [
                tier for tier, sources in lower_votes.items()
                if len(sources) >= MINIMUM_INDEPENDENT_SOURCES
            ]
            if plurality_tiers:
                tier = plurality_tiers[0]
                selected_sources = set(tier_votes[tier])
                verified = len(selected_sources) >= MINIMUM_INDEPENDENT_SOURCES
                conflict = conflict or len(tier_votes) > 1
                if tier not in POSITIVE_TIERS:
                    lower_tier_overrides += 1
                    note = "Lower tier selected because more independent sources support it than any competing tier."
                else:
                    note = "Tier selected by the most independent source votes." if conflict else None
            elif len(positive_sources) >= MINIMUM_INDEPENDENT_SOURCES:
                # On unresolved positive-tier ties, keep the conservative
                # Loved/Really Liked resolution used before source voting.
                tier = "Really Liked" if "Really Liked" in positive_sources.values() else "Loved"
                selected_sources = set(positive_sources)
                verified = True
                note = "Loved/Really Liked disagreement normalized to Really Liked." if len(set(positive_sources.values())) > 1 else None
            elif lower_consensus:
                # Two sources agreeing below a lone higher claim override it.
                # If several lower tiers have a two-source consensus, choose
                # the highest tier with the largest supporting group.
                tier = max(
                    lower_consensus,
                    key=lambda candidate: (
                        len(lower_votes[candidate]), TIER_RANK[candidate]
                    ),
                )
                selected_sources = set(lower_votes[tier])
                verified = True
                lower_tier_overrides += 1
                conflict = True
                note = "Lower tier selected by agreement of multiple independent sources."
            elif (
                len(positive_sources) == 1
                and sum(len(sources) for sources in lower_votes.values()) == 1
            ):
                # A one-to-one positive/lower disagreement resolves to the
                # lower tier, which remains unverified without corroboration.
                tier = next(iter(lower_votes))
                selected_sources = set(lower_votes[tier])
                verified = False
                lower_tier_overrides += 1
                conflict = True
                note = "Lower tier selected in a one-to-one positive/lower conflict."
            elif positive_sources:
                tier = next(iter(positive_sources.values()))
                selected_sources = set(positive_sources)
                verified = False
                note = "Only one eligible source supports this positive tier."
            else:
                # Lower-only source pairs are retained in source tables but
                # are not added to the positive gift compilation.
                continue

        source_names = sorted(selected_sources)
        # A source capped below Loved cannot distinguish the app's two-arrow
        # tier. Its Really Liked rows are a lower bound, not affirmative
        # evidence against an explicit Loved claim. Protect a strict majority
        # of Loved-capable sources from being downgraded by such sources.
        # Single-source Loved claims still follow the normal conservative
        # tie handling, and lower-tier outcomes are not overridden here.
        explicit_loved = {
            source for source, source_tier in source_votes.items()
            if source in loved_capable_sources and source_tier == "Loved"
        }
        explicit_really_liked = {
            source for source, source_tier in source_votes.items()
            if source in loved_capable_sources and source_tier == "Really Liked"
        }
        if (
            not direct_tier
            and tier == "Really Liked"
            and len(explicit_loved) >= MINIMUM_INDEPENDENT_SOURCES
            and len(explicit_loved) > len(explicit_really_liked)
        ):
            tier = "Loved"
            selected_sources = explicit_loved
            source_names = sorted(selected_sources)
            verified = True
            conflict = True
            loved_tier_protections += 1
            note = (
                "Multi-source explicit Loved claim retained; tier-capped "
                "sources cannot downgrade it."
            )

        con.execute(
            """INSERT INTO reactions
               (character_id,gift_id,tier,verification_status,eligible_source_count,
                eligible_sources,tier_conflict_normalized,direct_confirmation,notes)
               VALUES(?,?,?,?,?,?,?,?,?)""",
            (character_id, gift_id, tier, "verified" if verified else "unverified",
             len(source_names), "; ".join(source_names), int(conflict),
             int(direct_tier is not None), note),
        )
        report.append({
            "character": character,
            "gift": gift,
            "tier": tier,
            "verification_status": "verified" if verified else "unverified",
            "eligible_source_count": len(source_names),
            "eligible_sources": "; ".join(source_names),
            "tier_conflict_normalized": str(conflict).lower(),
            "direct_confirmation": str(direct_tier is not None).lower(),
        })

    with REPORT.open("w", newline="", encoding="utf-8") as report_file:
        writer = csv.DictWriter(report_file, fieldnames=report[0].keys(), lineterminator="\n")
        writer.writeheader()
        writer.writerows(report)

    con.commit()
    summary = {
        "compiled_pairs": len(report),
        "verified": sum(row["verification_status"] == "verified" for row in report),
        "unverified": sum(row["verification_status"] == "unverified" for row in report),
        "lower_tier_overrides": lower_tier_overrides,
        "loved_tier_protections": loved_tier_protections,
        "directly_confirmed": sum(row["direct_confirmation"] == "true" for row in report),
    }
    con.close()
    return summary


if __name__ == "__main__":
    print(consolidate())
