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
    "Q", "R", "Grade", "Window_role", "Age_Ma", "Age_min", "Age_max", "Age_basis",
    "Reference", "DOI", "Source_database", "Source_record", "Notes",
    "Plate_ID", "Plate_Name", "Recon_age_Ma",
]

# Poles outside the nominal 600–750 Ma window are retained as explicit
# boundary anchors so that the Tonian–Cryogenian and Ediacaran ends of the
# path are not artificially truncated. Never blur them into the core window.
ROLE_OVERRIDES = {
    "G750-03": "upper anchor",  # 760 Ma, lower Liantuo member
    "G750-14": "upper anchor",  # 762 Ma, Malani
    "G750-15": "upper anchor",  # 758 Ma, Kitoi
    "G750-16": "upper anchor",  # 755 Ma, Mundine Well
    "G750-17": "upper anchor",  # 751 Ma, Chuar Group
    "G750-18": "lower anchor",  # 590 Ma, Bunyeroo
    "G750-19": "lower anchor",  # 592 Ma, Bull Arm
}

# GPlates plate assignment for the interactive reconstruction map.
# Source: Li, Liu & Ernst (2023, Earth-Science Reviews 238:104336,
# DOI 10.1016/j.earscirev.2023.104336), supplementary 2000-540 Ma
# full-plate model, scenarios 90E/90W. Recon_age_Ma is the topological
# snapshot used for display; poles above 750 Ma are clamped to 750 Ma
# because the model has no resolved continental topologies older than 750 Ma.
PLATE_ASSIGNMENTS = {
    "G750-01": ("101",  "Laurentia / Rodinia remnant", "719"),
    "G750-02": ("501",  "India (incl. Oman)", "726.1"),
    "G750-03": ("602",  "South China-Tarim", "750"),
    "G750-04": ("602",  "South China", "636.3"),
    "G750-05": ("580",  "Tarim", "675"),
    "G750-06": ("8013", "S-W Australia + Mawson", "640"),
    "G750-07": ("8013", "S-W Australia + Mawson", "633"),
    "G750-08": ("580",  "Tarim", "625"),
    "G750-09": ("302",  "Baltica", "616"),
    "G750-10": ("101",  "Rodinia remnant", "680"),
    "G750-11": ("101",  "Rodinia remnant", "680"),
    "G750-12": ("101",  "Laurentia", "615"),
    "G750-13": ("602",  "South China - Tarim", "720"),
    "G750-14": ("501",  "India", "750"),
    "G750-15": ("101",  "Rodinia remnant (Siberia unseparated at 750 Ma)", "750"),
    "G750-16": ("8013", "Australia-Mawson", "750"),
    "G750-17": ("101",  "Rodinia", "750"),
    "G750-18": ("8013", "Mawson+WAC", "590"),
    "G750-19": ("714",  "West Gondwana", "592"),
}

# Categorical, CVD-checkable palette (ColorBrewer Paired + Dark2 accents).
# Oceanic plates not in this map are drawn in neutral grey.
PLATE_PALETTE = {
    "101": "#1f78b4", "294": "#a6cee3", "302": "#33a02c", "401": "#e31a1c",
    "501": "#ff7f00", "580": "#b2df8a", "601": "#6a3d9a", "602": "#fb9a99",
    "714": "#b15928", "716": "#cab2d6", "717": "#1b9e77", "8011": "#ffff99",
    "8013": "#e377c2",
}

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
        Component="ChRT magnetite; 51 tilt-corrected dike VGPs (45 reversed, 6 normal)",
        SLAT="", SLONG="", PLAT="17.8", PLONG="110.1", A95="2.5",
        dp="", dm="", Q="—", R="—", Grade="A",
        Age_Ma="726.1", Age_min="725.7", Age_max="726.5",
        Age_basis="Shaat dikes coeval with Leger Granite; ID-TIMS U-Pb 726.1 +/- 0.4 Ma; dike dates 725 +/- 9 and 727 +/- 16 Ma",
        Reference="Swanson-Hysell et al. (2025) Geology 53(11):909-913",
        DOI="10.1130/G53450.1",
        Source_database="Zotero + IMA (primary PDF)",
        Source_record="Zotero FZFQMLKB / SMPJYVTM; IMA Foun&FronofPlanetSci",
        Notes="Revised pole supersedes the earlier 20-dike Shaat compilation (Antonio et al. 2026: 25.9N/104.9E, A95 7.2 deg, Q4/R5, Grade B). New result: K=65.1, N=51, site paleolatitude 37.5 +/- 2.5 N; positive reversal test and conglomerate test (R=3.9 < Ro95=6.4). Grade A is the compilation assessment based on the documented tests; the paper does not assign a Nordic grade or Q/R subscores, so Q/R remain unscored. Site mean coordinates are not stated in the main text and are left blank rather than copied from the superseded result.",
    ),
    dict(
        Code="G750-03", Block="South China", Unit="Liantuo Fm lower member (LTM1)",
        Component="ChRT sandstone; 12 sites/128 samples; fold+reversal positive",
        SLAT="30.8", SLONG="110.9", PLAT="20.0", PLONG="148.7", A95="10.0",
        dp="8.7", dm="10.0", Q="6", R="6", Grade="B",
        Age_Ma="760", Age_min="750", Age_max="770",
        Age_basis="Tuff U-Pb 763+/-10 / 770+/-6 / 767+/-3 Ma; upper member top 748+/-12 Ma; ca. 760 Ma assigned in master table and Jing et al. 2021",
        Reference="Jing et al. (2021) Geology 49(4):463-467", DOI="10.1130/G47807.1",
        Source_database="User master table",
        Source_record="1300-541Ma sheet, Liantuo Fm lower member LTM1 (row 63)",
        Notes="Upper boundary anchor. A95 = dm; no significant inclination shallowing from AMS (Jing 2016); combined with Jing 2015 upper member for fold test. Age harmonised to master-table 760 Ma (previous 763 Ma retained in age basis).",
    ),
    dict(
        Code="G750-04", Block="South China", Unit="Nantuo Fm",
        Component="ChRT",
        SLAT="28.5", SLONG="109.8", PLAT="9.3", PLONG="165.0", A95="4.3",
        dp="", dm="", Q="7", R="6", Grade="A",
        Age_Ma="636.3", Age_min="631.4", Age_max="641.2",
        Age_basis="Guzhang/Long'e sections; 636.3 +/- 4.9 Ma (Zhang et al. 2013 primary paper)",
        Reference="Zhang, Evans, Li, Wu, Jiang, Dong, Zhao, Raub & Yang (2013) J Asian Earth Sci 72:164-177",
        DOI="10.1016/j.jseaes.2012.11.022",
        Source_database="User master table + primary paper",
        Source_record="1300-541Ma sheet, Nantuo Fm (row 35); DOI/age/PLONG corrected against primary abstract",
        Notes="First Nantuo pole to pass a strata-bound reversal test. Master table rounded age to 645 Ma and PLONG to 165.9E; primary paper reports 636.3 +/- 4.9 Ma and 9.3N/165.0E, A95=4.3. Q4/R4 = f.",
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
    dict(
        Code="G750-13", Block="South China", Unit="Liantuo Fm upper member (LTM2)",
        Component="ChRT sandstone; high-T H component up to 690 C; 5 polarity chrons; fold + reversal positive",
        SLAT="", SLONG="", PLAT="13.2", PLONG="155.2", A95="5.3",
        dp="4.5", dm="5.8", Q="—", R="—", Grade="B",
        Age_Ma="720", Age_min="", Age_max="",
        Age_basis="SIMS U-Pb detrital zircons 780-714 Ma; 720 Ma assigned to the H component by Jing et al. 2015",
        Reference="Jing, Yang, Tong & Han (2015) Precambrian Research 268:194-211",
        DOI="10.1016/j.precamres.2015.07.007",
        Source_database="User master table README note + primary paper",
        Source_record="Master table README row 50; ScienceDirect abstract S0301926815002387",
        Notes="Core-window addition 2026-12-04. Master table had deliberately excluded this pole because Evans et al. (2021) gave it no Nordic A grade; Q/R therefore left as '—', never back-filled. Grand mean of Jing et al. 2015 (12.7N/157.4E, dp/dm 4.5/5.8) and Evans et al. (2000). Distinct from the unpublished thesis variant 15N/157.3E. Sampling-site coordinates not transcribed (Yichang/Changyang area).",
    ),
    dict(
        Code="G750-14", Block="India", Unit="Malani Igneous Suite 2 combined",
        Component="ChRT",
        SLAT="25.3", SLONG="72.6", PLAT="69.4", PLONG="75.7", A95="6.5",
        dp="", dm="", Q="6", R="6", Grade="A",
        Age_Ma="762", Age_min="752", Age_max="771",
        Age_basis="Master-table age bracket; GPMDB 9728",
        Reference="Meert et al. compilation (includes 2013 data)", DOI="",
        Source_database="User master table",
        Source_record="1300-541Ma sheet row 30; GPMDB 9728",
        Notes="Upper boundary anchor added 2026-12-04: nominal age >750 Ma but Q/R>=4 and it constrains the Tonian end of the window. Do not merge with the 720 Ma poles.",
    ),
    dict(
        Code="G750-15", Block="Siberia–west", Unit="Kitoi Cryogenian dykes",
        Component="ChRT",
        SLAT="52.3", SLONG="102.8", PLAT="1.1", PLONG="22.4", A95="7.4",
        dp="", dm="", Q="6", R="6", Grade="A",
        Age_Ma="758", Age_min="754", Age_max="762",
        Age_basis="Master-table age bracket; GPMDB 9409",
        Reference="Pisarevsky et al. 2013a,b", DOI="",
        Source_database="User master table",
        Source_record="1300-541Ma sheet row 31; GPMDB 9409",
        Notes="Upper boundary anchor added 2026-12-04: nominal age >750 Ma; retained because it passes Q/R>=4 and brackets the Tonian–Cryogenian transition.",
    ),
    dict(
        Code="G750-16", Block="Australia–W", Unit="Mundine Well Dykes 2 combined",
        Component="ChRT",
        SLAT="-25.5", SLONG="115.0", PLAT="45.3", PLONG="135.4", A95="4.1",
        dp="", dm="", Q="6", R="5", Grade="B",
        Age_Ma="755", Age_min="752", Age_max="758",
        Age_basis="U-Pb baddeleyite/zircon constraints; GPMDB 8561",
        Reference="Wingate and Giddings 2000", DOI="",
        Source_database="User master table",
        Source_record="1300-541Ma sheet row 32; GPMDB 8561",
        Notes="Upper boundary anchor added 2026-12-04: 755 Ma just above nominal 750 Ma; frequently cited Rodinia constraint, so omission from the skeleton was a real gap.",
    ),
    dict(
        Code="G750-17", Block="Laurentia", Unit="Chuar Group (Carbon Butte–Awatubi members)",
        Component="ChRT red beds; N=23 sites; parametric fold test positive 60-101%; E/I inclination correction f=0.9",
        SLAT="36.3", SLONG="248.1", PLAT="14.2", PLONG="163.8", A95="3.5",
        dp="", dm="", Q="6", R="6", Grade="A",
        Age_Ma="751", Age_min="744", Age_max="758",
        Age_basis="Re-Os 751.0 +/- 7.6 Ma; combined with re-analysed Weil (2004) data",
        Reference="Eyster, Weiss et al. (2020) GSA Bulletin 132(3-4):710-733",
        DOI="10.1130/B35157.1",
        Source_database="User master table",
        Source_record="1300-541Ma sheet row 64",
        Notes="Upper boundary anchor added 2026-12-04: 751 Ma at the nominal edge; high-precision Re-Os age and positive fold test make it a useful Tonian anchor.",
    ),
    dict(
        Code="G750-18", Block="Australia-S", Unit="Bunyeroo Formation",
        Component="ChRT",
        SLAT="-31.6", SLONG="138.6", PLAT="18.1", PLONG="196.3", A95="8.8",
        dp="", dm="", Q="6", R="6", Grade="A",
        Age_Ma="590", Age_min="565", Age_max="615",
        Age_basis="Schmidt & Williams (1996) age constraint; broad bracket; GPMDB 8114",
        Reference="Schmidt and Williams (1996 age constraint); GPMDB 8114", DOI="",
        Source_database="User master table",
        Source_record="1300-541Ma sheet row 40; GPMDB 8114",
        Notes="Lower boundary anchor added 2026-12-04: nominal age <600 Ma with a wide 565-615 Ma bracket; downweight in any weighted APWP fit.",
    ),
    dict(
        Code="G750-19", Block="Avalonia (West)", Unit="Bonavista Bull Arm Fm (combined)",
        Component="Volcano-sedimentary sequence; combined with Pisarevsky et al. 2012",
        SLAT="48.3", SLONG="307.0", PLAT="-15.5", PLONG="278.2", A95="11.9",
        dp="", dm="", Q="7", R="6", Grade="A",
        Age_Ma="592", Age_min="589", Age_max="594",
        Age_basis="Wen et al. 2020 combined pole (BA-b)",
        Reference="Wen, Evans, Anderson & McCausland (2020) EPSL 552:116591",
        DOI="10.1016/j.epsl.2020.116591",
        Source_database="User master table",
        Source_record="1300-541Ma sheet row 62",
        Notes="Lower boundary anchor added 2026-12-04: 592 Ma just below nominal 600 Ma; A95 11.9 deg -- downweight in weighted fits.",
    ),
]


def main() -> None:
    out = Path(__file__).resolve().parents[1] / "data" / "global_poles_750_600.csv"
    out.parent.mkdir(parents=True, exist_ok=True)
    with out.open("w", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, fieldnames=HEADER, extrasaction="raise")
        writer.writeheader()
        for p in POLES:
            p["Window_role"] = ROLE_OVERRIDES.get(p["Code"], "core")
            plate_id, plate_name, recon_age = PLATE_ASSIGNMENTS[p["Code"]]
            p["Plate_ID"] = plate_id
            p["Plate_Name"] = plate_name
            p["Recon_age_Ma"] = recon_age
            assert set(p) == set(HEADER), (p["Code"], set(HEADER) - set(p))
            writer.writerow(p)
    print(f"wrote {len(POLES)} poles -> {out}")


if __name__ == "__main__":
    main()
