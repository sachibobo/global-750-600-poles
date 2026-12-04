#!/usr/bin/env python3
"""Build static GPlates plate and rotated-pole assets for the interactive map.

This script needs pygplates 1.0+ and the Li et al. (2023) 2000-540 Ma
supplementary GPlates files. The generated JSON assets are committed to the
repository, so the GitHub Pages rebuild only needs the Python standard library.

Run with the local pygplates venv:
    ~/pygplates_venv/bin/python scripts/build_gplates_assets.py

Optional:
    GPLATES_DIR=/path/to/supplementary ~/pygplates_venv/bin/python scripts/build_gplates_assets.py
"""
from __future__ import annotations

import csv
import json
import os
import sys
import tempfile
from pathlib import Path

import pygplates

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent
sys.path.insert(0, str(HERE))
from seed_data import PLATE_ASSIGNMENTS, PLATE_PALETTE  # noqa: E402

DEFAULT_GPLATES_DIR = Path(
    "/Users/sachi/Downloads/"
    "Supplementary Material 10 – GPlates project files for the two alternative "
    "global 2000–540 Ma full-plate animations with associated geotectonic databases"
)
ASSETS = ROOT / "assets"
CSV_PATH = ROOT / "data" / "global_poles_750_600.csv"

SCENARIOS = {
    "90E": ("EDRG_90E_2000-540Ma.rot", "EDRG_topology_90E_2000-540Ma.gpml",
            "EDRG_boundary_90E_2000-540Ma.gpml"),
    "90W": ("EDRG_90W_2000-540Ma.rot", "EDRG_topology_90W_2000-540Ma.gpml",
            "EDRG_boundary_90W_2000-540Ma.gpml"),
}
COASTLINES = "Continental_outlines.shp"
# Decimation and rounding keep the two coastline assets < 1.5 MB combined.
COAST_STEP = 3
COAST_DECIMALS = 1
SOURCE = (
    "Li, Liu & Ernst (2023) Earth-Science Reviews 238:104336, "
    "doi:10.1016/j.earscirev.2023.104336; supplementary 2000-540 Ma "
    "full-plate GPlates project files."
)


def build_coastlines(rotation_model: pygplates.RotationModel, gdir: Path,
                     ages: list[float], pole_ids: set[str]) -> dict[str, dict]:
    """Reconstruct continental outlines to each snapshot and return compact GeoJSON.

    The source shapefile is the Li et al. (2023) supplementary ``Continental_outlines.shp``
    (coastlines / craton boundaries, digitised in present-day coordinates). Rings are
    decimated and split at the antimeridian so d3 draws no cross-globe chords.
    """
    path = gdir / COASTLINES
    if not path.exists():
        raise FileNotFoundError(path)
    features = pygplates.FeatureCollection(str(path))
    by_age: dict[str, dict] = {}
    for age in ages:
        recs: list = []
        pygplates.reconstruct(features, rotation_model, recs, age)
        out_features = []
        for rec in recs:
            geom = rec.get_reconstructed_geometry()
            if not isinstance(geom, pygplates.PolygonOnSphere):
                continue
            pts = list(geom.get_exterior_ring_points())[::COAST_STEP]
            ll = [
                [round(p.to_lat_lon()[1], COAST_DECIMALS),
                 round(p.to_lat_lon()[0], COAST_DECIMALS)]
                for p in pts
            ]
            if len(ll) < 3:
                continue
            # Split whenever consecutive longitudes jump across +/-180.
            segments: list[list[list[float]]] = []
            current = [ll[0]]
            for a, b in zip(ll, ll[1:]):
                if abs(b[0] - a[0]) > 180:
                    if len(current) > 1:
                        segments.append(current)
                    current = [b]
                else:
                    current.append(b)
            if len(current) > 1:
                segments.append(current)
            if not segments:
                continue
            pid = str(rec.get_feature().get_reconstruction_plate_id())
            out_features.append({
                "type": "Feature",
                "properties": {
                    "plate_id": pid,
                    "name": rec.get_feature().get_name() or "",
                    "color": PLATE_PALETTE.get(pid, "#64748b"),
                    "has_pole": pid in pole_ids,
                },
                "geometry": {"type": "MultiLineString", "coordinates": segments},
            })
        by_age[f"{age:g}"] = {"type": "FeatureCollection", "features": out_features}
    return by_age


def load_poles() -> list[dict]:
    with CSV_PATH.open(encoding="utf-8") as f:
        rows = list(csv.DictReader(f))
    assert len(rows) == len(PLATE_ASSIGNMENTS)
    for r in rows:
        assert r["Plate_ID"] == PLATE_ASSIGNMENTS[r["Code"]][0]
    return rows


def enrich_geojson(geojson: dict, pole_ids: set[str]) -> dict:
    for feature in geojson.get("features", []):
        props = feature.setdefault("properties", {})
        pid = str(props.get("PLATEID1", ""))
        props["plate_id"] = pid
        props["plate_name"] = props.get("NAME") or ""
        props["color"] = PLATE_PALETTE.get(pid, "#cbd5e1")
        props["has_pole"] = pid in pole_ids
        props["kind"] = "oceanic" if pid.isdigit() and int(pid) >= 9000 else "continental"
    return geojson


def build_scenario(name: str, gdir: Path, poles: list[dict]) -> None:
    rot_name, topo_name, boundary_name = SCENARIOS[name]
    rot_path = gdir / rot_name
    topo_path = gdir / topo_name
    boundary_path = gdir / boundary_name
    for p in (rot_path, topo_path, boundary_path):
        if not p.exists():
            raise FileNotFoundError(p)

    rotation_model = pygplates.RotationModel(str(rot_path))
    topo_model = pygplates.TopologicalModel([str(topo_path), str(boundary_path)], str(rot_path))
    pole_ids = {r["Plate_ID"] for r in poles}
    ages = sorted({float(PLATE_ASSIGNMENTS[r["Code"]][2]) for r in poles})
    by_age: dict[str, dict] = {}
    coast_by_age = build_coastlines(rotation_model, gdir, ages, pole_ids)

    with tempfile.TemporaryDirectory() as tmp:
        for age in ages:
            out = Path(tmp) / f"plates_{age}.geojson"
            topo_model.topological_snapshot(age).export_resolved_topologies(str(out))
            with out.open(encoding="utf-8") as f:
                geo = json.load(f)
            by_age[f"{age:g}"] = enrich_geojson(geo, pole_ids)

    pole_payload = []
    for r in poles:
        plate_id, plate_name, recon_age_s = PLATE_ASSIGNMENTS[r["Code"]]
        recon_age = float(recon_age_s)
        finite = rotation_model.get_rotation(
            to_time=recon_age, moving_plate_id=int(plate_id)
        )
        point = finite * pygplates.PointOnSphere(
            float(r["PLAT"]), float(r["PLONG"])
        )
        rlat, rlon = point.to_lat_lon()
        pole_payload.append({
            "code": r["Code"],
            "block": r["Block"],
            "unit": r["Unit"],
            "age": float(r["Age_Ma"]),
            "recon_age": recon_age,
            "plate_id": plate_id,
            "plate_name": plate_name,
            "color": PLATE_PALETTE[plate_id],
            "orig_lat": float(r["PLAT"]),
            "orig_lon": float(r["PLONG"]),
            "recon_lat": round(rlat, 4),
            "recon_lon": round((rlon + 360.0) % 360.0, 4),
            "a95": float(r["A95"]) if r["A95"] else None,
            "q": r["Q"],
            "r": r["R"],
            "grade": r["Grade"],
            "role": r["Window_role"],
            "reference": r["Reference"],
        })

    (ASSETS / f"plates_{name}.json").write_text(
        json.dumps({"scenario": name, "source": SOURCE, "ages": by_age},
                   ensure_ascii=False, separators=(",", ":")) + "\n",
        encoding="utf-8",
    )
    (ASSETS / f"poles_{name}.json").write_text(
        json.dumps({"scenario": name, "source": SOURCE, "poles": pole_payload},
                   ensure_ascii=False, separators=(",", ":")) + "\n",
        encoding="utf-8",
    )
    (ASSETS / f"coastlines_{name}.json").write_text(
        json.dumps({
            "scenario": name,
            "source": SOURCE + " Continental_outlines.shp coastline polygons.",
            "step": COAST_STEP,
            "ages": coast_by_age,
        }, ensure_ascii=False, separators=(",", ":")) + "\n",
        encoding="utf-8",
    )
    print(f"{name}: {len(by_age)} snapshots, {len(pole_payload)} rotated poles, "
          f"coastline features {sum(len(v['features']) for v in coast_by_age.values())}")


def main() -> None:
    gdir = Path(os.environ.get("GPLATES_DIR", str(DEFAULT_GPLATES_DIR)))
    ASSETS.mkdir(parents=True, exist_ok=True)
    poles = load_poles()
    for name in SCENARIOS:
        build_scenario(name, gdir, poles)
    (ASSETS / "plate_palette.json").write_text(
        json.dumps(PLATE_PALETTE, indent=2, ensure_ascii=False) + "\n",
        encoding="utf-8",
    )
    print(f"wrote assets -> {ASSETS}")


if __name__ == "__main__":
    main()
