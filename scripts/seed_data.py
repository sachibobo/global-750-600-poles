#!/usr/bin/env python3
"""Generate data/global_poles_750_600.csv from audited source records.

All records were transcribed from the user's master pole table
(/Users/sachi/WorkBuddy/2026-11-04-23-24-38/output/全球板块古地磁极数据表_1300-200Ma_Q-R筛选.xlsx,
sheet 1300-541Ma_前寒武) and the two monitored GitHub pole databases
(Baltica_poles.csv, nordic_summaries_combined.csv), 2026-12-04.

Run: python3 scripts/seed_data.py
The script rewrites the CSV deterministically with csv.writer so quoting
and column alignment are guaranteed. Never hand-edit the CSV with a
text editor; edit this file instead.
"""
from __future__ import annotations

import csv
from pathlib import Path

HEADER = [
    "Code", "Block", "Unit", "Component",
    "SLAT", "SLONG", "PLAT", "PLONG", "A95", "dp", "dm",
    "Q", "R", "Grade", "Age_Ma", "Age_min", "Age_max", "Age_basis",
    "Reference", "DOI", "Source_database", "Source_record", "Notes",
]

# Each row is a dict keyed by HEADER names. Empty string = not reported.
POLES = [
    dict(
        Code="G750-01", Block="Laurentia", Unit="Franklin LIP (grand mean)",
        Component="ChRT magnetite; mixed polarity; 56 site VGPs",
        SLAT="73.0", SLONG="275.4", PLAT="6.6", PLONG="162.1", A95="3.0",
        dp="", dm="", Q="6", R="7", Grade="A",
        Age_Ma="719", Age_min="718", Age_max="720",
        Age_basis="Six zircon 206Pb/238U dates 718.61-719.86 Ma (Pu et al. 2022); supersedes earlier baddeleyite dates",
        Reference="Denyszyn et al. (2009) Can J Earth Sci 46:689-705", DOI="",
        Source_database="Laurentia DB",
        Source_record="nordic_summaries_combined.csv: Franklin event grand mean; MagIC 20950",
        Notes="Recalculated from 28 normal + 28 reverse VGPs of prior Canadian Franklin studies; Grade A/Nordic; Grade E+21 A",
    ),
    dict(
        Code="G750-02", Block="India-Oman (Mirbat)", Unit="Shaat dyke swarm",
        Component="ChRT; N=20 dykes",
        SLAT="17.0", SLONG="54.7", PLAT="25.9", PLONG="104.9", A95="7.2",
        dp="", dm="", Q="4", R="5", Grade="B",
        Age_Ma="720", Age_min="715", Age_max="725",
        Age_basis="Ar/Ar orthopyroxene ca. 720 Ma",
        Reference="Antonio et al. (2026) Gondwana Research 149:113-126",
        DOI="10.1016/j.gr.2025.08.005",
        Source_database="User master table",
        Source_record="1300-541Ma sheet, Shaat dyke swarm",
        Notes="Omani block attached to Indian shield; at Sturtian onset the Omani-India-Seychelles-Madagascar assembly at ~40 deg paleolatitude (author interpretation)",
    ),
    dict(
        Code="G750-03", Block="South China", Unit="Liantuo Fm lower member (LTM1)",
        Component="ChRT sandstone; 12 sites/128 samples; fold+reversal positive",
        SLAT="30.8", SLONG="110.9", PLAT="20.0", PLONG="148.7", A95="10.0",
        dp="8.7", dm="10.0", Q="6", R="6", Grade="B",
        Age_Ma="763", Age_min="", Age_max="",
        Age_basis="Tuff U-Pb 763+/-10 / 770+/-6 / 767+/-3 Ma; upper member top 748+/-12 Ma",
        Reference="Jing et al. (2021) Geology", DOI="",
        Source_database="User master table",
        Source_record="1300-541Ma sheet, Liantuo Fm lower member LTM1",
        Notes="A95 = dm; no significant inclination shallowing from AMS (Jing 2016); combined with Jing 2015 upper member for fold test",
    ),
    dict(
        Code="G750-04", Block="South China", Unit="Nantuo Fm",
        Component="ChRT",
        SLAT="28.5", SLONG="109.8", PLAT="9.3", PLONG="165.9", A95="4.3",
        dp="", dm="", Q="7", R="6", Grade="A",
        Age_Ma="645", Age_min="636", Age_max="654",
        Age_basis="Nantuo Fm diamictite; Marinoan deglaciation",
        Reference="Zhang et al. (2013)", DOI="",
        Source_database="User master table",
        Source_record="1300-541Ma sheet, Nantuo Fm",
        Notes="Q4/R4 = f",
    ),
    dict(
        Code="G750-05", Block="Tarim", Unit="Qiaoenbrak Fm",
        Component="ChRT",
        SLAT="40.9", SLONG="79.5", PLAT="6.3", PLONG="197.5", A95="8.6",
        dp="", dm="", Q="5", R="6", Grade="B",
        Age_Ma="675", Age_min="635", Age_max="715",
        Age_basis="Detrital/zircon constraints on Qiaoenbrak Fm",
        Reference="Wen et al. (2013)", DOI="",
        Source_database="User master table",
        Source_record="1300-541Ma sheet, Qiaoenbrak Fm",
        Notes="Age range wide (635-715 Ma); use with caution for TPW",
    ),
    dict(
        Code="G750-06", Block="Australia-S", Unit="Elatina Formation (mean of 4)",
        Component="ChRT; mean of 4 sites",
        SLAT="-32.0", SLONG="138.5", PLAT="-49.9", PLONG="344.4", A95="13.5",
        dp="", dm="", Q="7", R="7", Grade="A",
        Age_Ma="640", Age_min="635", Age_max="645",
        Age_basis="Elatina Fm; Marinoan cap sequence",
        Reference="Working Group (2009)", DOI="",
        Source_database="User master table",
        Source_record="1300-541Ma sheet, MEAN Elatina Formation",
        Notes="Q4/R4 = Ff; A95 13.5 deg -- downweight in weighted fits",
    ),
    dict(
        Code="G750-07", Block="Australia-S", Unit="Nuccaleena Formation",
        Component="ChRT",
        SLAT="-31.6", SLONG="138.8", PLAT="-32.3", PLONG="350.8", A95="3.4",
        dp="", dm="", Q="7", R="6", Grade="A",
        Age_Ma="633", Age_min="630", Age_max="635",
        Age_basis="Nuccaleena cap carbonate; basal Ediacaran",
        Reference="Schmidt et al. (2009)", DOI="",
        Source_database="User master table",
        Source_record="1300-541Ma sheet, Nuccaleena Formation",
        Notes="Q4/R4 = f",
    ),
    dict(
        Code="G750-08", Block="Tarim", Unit="Lower Sugetbrak Fm",
        Component="ChRT",
        SLAT="41.0", SLONG="79.6", PLAT="-21.1", PLONG="87.4", A95="6.6",
        dp="", dm="", Q="7", R="6", Grade="A",
        Age_Ma="625", Age_min="615", Age_max="635",
        Age_basis="Detrital zircon + chemostratigraphy",
        Reference="Wen et al. (2017)", DOI="",
        Source_database="User master table",
        Source_record="1300-541Ma sheet, Lower Sugetbrak Fm",
        Notes="Q4/R4 = cf",
    ),
    dict(
        Code="G750-09", Block="Baltica", Unit="Egersund dykes (revised)",
        Component="ChRT; N=9 dykes + baked contacts; positive baked-contact test (5 sites)",
        SLAT="58.5", SLONG="6.0", PLAT="20.8", PLONG="89.0", A95="5.4",
        dp="", dm="", Q="5", R="6", Grade="B",
        Age_Ma="616", Age_min="613", Age_max="619",
        Age_basis="Egersund dyke swarm U-Pb constraints",
        Reference="Xue, Domeier et al. (2026) G-cubed e2025GC012730",
        DOI="10.1029/2025GC012730",
        Source_database="User master table",
        Source_record="1300-541Ma sheet, revised Egersund pole",
        Notes="Replaces Walderhaug et al. (2007) old pole (31.4N/44.1E, A95 15.7); ~42 deg shift; A95 from direction-statistics Monte Carlo",
    ),
    dict(
        Code="G750-10", Block="Baltica", Unit="Bakeevo formation",
        Component="ChRT",
        SLAT="", SLONG="", PLAT="51.5", PLONG="308.8", A95="5.9",
        dp="", dm="", Q="—", R="—", Grade="B",
        Age_Ma="680", Age_min="", Age_max="",
        Age_basis="",
        Reference="Fedorova et al. (2014)", DOI="",
        Source_database="Baltica DB",
        Source_record="Baltica_poles.csv B9",
        Notes="Star in original unit name marks revised/merged entry; Q/R not scored by source database",
    ),
    dict(
        Code="G750-11", Block="Baltica", Unit="Kurgashlya formation",
        Component="ChRT",
        SLAT="", SLONG="", PLAT="59.8", PLONG="334.2", A95="5.3",
        dp="", dm="", Q="—", R="—", Grade="B",
        Age_Ma="680", Age_min="", Age_max="",
        Age_basis="",
        Reference="Fedorova et al. (2014)", DOI="",
        Source_database="Baltica DB",
        Source_record="Baltica_poles.csv B10",
        Notes="Star in original unit name; no Q/R subscores in Baltica DB; sample coordinates from Clat/Clong (paleo not present-day)",
    ),
    dict(
        Code="G750-12", Block="Laurentia", Unit="Long Range Dykes (3-dyke mean)",
        Component="ChRT; dykes 2/4/6; positive baked-contact test",
        SLAT="53.7", SLONG="303.3", PLAT="-12.3", PLONG="165.4", A95="20.0",
        dp="", dm="", Q="7", R="5", Grade="B",
        Age_Ma="615", Age_min="613", Age_max="617",
        Age_basis="U-Pb zircon+baddeleyite 615+/-2 Ma (Kamo et al. 1989); Kamo & Gower (1994) 615 +6/-4 Ma",
        Reference="Murthy et al. (1992) Can J Earth Sci 29:1224-1234", DOI="",
        Source_database="Laurentia DB",
        Source_record="nordic_summaries_combined.csv: Long Range Dykes; MagIC 20949",
        Notes="Replaces prior compilation value 19N/355.3E; recomputed from site VGPs in Swanson-Hysell et al. 2026; A95 20 deg -- downweight",
    ),
]


def main() -> None:
    out = Path(__file__).resolve().parents[1] / "data" / "global_poles_750_600.csv"
    out.parent.mkdir(parents=True, exist_ok=True)
    with out.open("w", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, fieldnames=HEADER, extrasaction="raise")
        writer.writeheader()
        for p in POLES:
            assert set(p) == set(HEADER), (p["Code"], set(HEADER) - set(p))
            writer.writerow(p)
    print(f"wrote {len(POLES)} poles -> {out}")


if __name__ == "__main__":
    main()
