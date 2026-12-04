# Global 750–600 Ma Paleomagnetic Pole Compilation

A database-linked working resource for Neoproterozoic paleomagnetic poles, modelled on the
[Baltica Precambrian Poles](https://seg-lab-helsinki.github.io/Baltica_Precambrian_Poles/index.html)
and [Laurentia Precambrian Poles](https://swanson-hysell-group.github.io/2026_Laurentia_Precambrian_poles/)
compilations.

**Live site:** https://sachibobo.github.io/global-750-600-poles/
**Status:** audited working compilation, 19 poles from 10 blocks, non-exhaustive.
**Core window:** 750–600 Ma (Sturtian through Ediacaran); boundary anchors extend it to 762–590 Ma and are tagged in `Window_role`.

## Structure

| Path | Contents |
|---|---|
| `data/global_poles_750_600.csv` | Source data — 27 columns, one row per pole. **This is the only file to edit for pole data.** |
| `scripts/seed_data.py` | Deterministic generator for the CSV from audited source records |
| `scripts/build_gplates_assets.py` | Regenerates GPlates plate polygons and rotated-pole JSON (needs pygplates venv) |
| `assets/` | Generated plate/pole/coastline GeoJSON and palette consumed by the interactive map |
| `scripts/rebuild.py` | Rebuilds all HTML pages from the CSV and assets (standard library only) |
| `pages/` | Generated: pole compilation, interactive map, paleolatitude, revisions, resources |
| `pole_assessments/` | Generated: one assessment page per pole |
| `.github/workflows/rebuild.yml` | Rebuilds and commits generated pages after data changes |

## Workflow

1. Edit `scripts/seed_data.py` (or `data/global_poles_750_600.csv` directly).
2. If pole ages or plate assignments changed, regenerate `assets/` with the local pygplates venv:
   `~/pygplates_venv/bin/python scripts/build_gplates_assets.py`.
3. Run `python3 scripts/rebuild.py`.
4. Commit. GitHub Pages serves the site from the `main` branch root; the Actions workflow only needs the standard library.

## Quality fields

`Q` = Van der Voo (1990) Q score; `R` = Meert et al. (2020) R score;
`Grade` = Nordic workshop grade from the source compilation (A/B, or the user table's own assignment).
“—” means the source gave no subscores; it is never back-filled by guesswork.

## Plate IDs and reconstruction map

Each pole has a `Plate_ID`, `Plate_Name` and `Recon_age_Ma`, assigned from the
[Li, Liu & Ernst (2023)](https://doi.org/10.1016/j.earscirev.2023.104336)
2000–540 Ma full-plate GPlates model (supplementary scenarios 90°E and 90°W).
The interactive map draws global plate polygons and reconstructed continental outlines
for the selected snapshot and rotates each pole with the finite rotation of its assigned
plate ID to that same snapshot. Pole, plate and coastline colours are keyed to the same
plate ID; the coastline layer can be toggled off. Drag the globe to change viewpoint,
scroll or pinch to zoom, or use the reset / fit-poles / north-pole / south-pole buttons.
The model's <code>Continental_outlines.shp</code> has only 58–59 valid outlines at 650–750 Ma
and ~192 at 590–600 Ma, so gaps in early snapshots are source coverage, not rendering failures.
Poles older than 750 Ma are shown at the 750 Ma snapshot because the model has no resolved
continental topologies older than that; their reported ages remain unchanged.

The reported-coordinate mode shows all poles at their original PLAT/PLONG with no
plate polygons. Do not overlay reported paleomagnetic poles directly on a
paleogeographic reconstruction without applying a plate rotation first.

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
- **Nominal window.** Seven poles are tagged `lower anchor` (590–592 Ma) or `upper anchor` (751–762 Ma) and lie outside the 750–600 Ma core; they are not blended into the core.
- **LTM2.** G750-13 (720 Ma upper Liantuo) is inside the core but has no Nordic A grade and no Q/R subscores in the source; Q/R are left as “—”.
- **Pole latitude ≠ site paleolatitude.** Convert with sampling coordinates before use.
- **Cross-block TPW tests** require rotating each block into a common reference frame first.
- **GPlates model choice.** Plate IDs and reconstruction geometry are one published model, not an independent observation. The 90°E and 90°W scenarios differ in absolute longitude; compare poles within one scenario only.
