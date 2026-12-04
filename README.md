# Global 750–600 Ma Paleomagnetic Pole Compilation

A database-linked working resource for Neoproterozoic paleomagnetic poles, modelled on the
[Baltica Precambrian Poles](https://seg-lab-helsinki.github.io/Baltica_Precambrian_Poles/index.html)
and [Laurentia Precambrian Poles](https://swanson-hysell-group.github.io/2026_Laurentia_Precambrian_poles/)
compilations.

**Live site:** https://sachibobo.github.io/global-750-600-poles/
**Status:** first release, 12 audited poles from 6 blocks, non-exhaustive.
**Age window:** 750–600 Ma (Sturtian through Ediacaran).

## Structure

| Path | Contents |
|---|---|
| `data/global_poles_750_600.csv` | Source data — 23 columns, one row per pole. **This is the only file to edit.** |
| `scripts/seed_data.py` | Deterministic generator for the CSV from audited source records |
| `scripts/rebuild.py` | Rebuilds all HTML pages from the CSV |
| `pages/` | Generated: pole compilation, interactive map, paleolatitude, revisions, resources |
| `pole_assessments/` | Generated: one assessment page per pole |
| `.github/workflows/rebuild.yml` | Rebuilds and commits generated pages after data changes |

## Workflow

1. Edit `scripts/seed_data.py` (or `data/global_poles_750_600.csv` directly).
2. Run `python3 scripts/rebuild.py`.
3. Commit. GitHub Pages serves the site from the `main` branch root.

## Quality fields

`Q` = Van der Voo (1990) Q score; `R` = Meert et al. (2020) R score;
`Grade` = Nordic workshop grade from the source compilation (A/B, or the user table's own assignment).
“—” means the source gave no subscores; it is never back-filled by guesswork.

## Provenance

Poles transcribed from:
- the user's master table `全球板块古地磁极数据表_1300-200Ma_Q-R筛选.xlsx`, sheet `1300-541Ma_前寒武`;
- `seg-lab-helsinki/Baltica_Precambrian_Poles` → `data/Baltica_poles.csv`;
- `swanson-hysell-group/2026_Laurentia_Precambrian_poles` → `data/nordic_summaries/nordic_summaries_combined.csv`.

Every row records its `Source_database` and `Source_record` for traceability.
Coordinates, ages and scores come from source fields; no value is invented.

## Caveats

- **Non-exhaustive.** This is a working skeleton, not a complete global compilation.
- **Uneven coverage.** Baltica has no reliable pole between 848 and 680 Ma; do not interpolate.
- **Nominal window.** G750-03 (Liantuo Fm lower member) is 763 Ma, just outside the 750 Ma upper bound; it is retained deliberately as the Tonian–Cryogenian anchor.
- **Pole latitude ≠ site paleolatitude.** Convert with sampling coordinates before use.
- **Cross-block TPW tests** require rotating each block into a common reference frame first.
