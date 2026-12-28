#!/usr/bin/env python3
"""Generate a deterministic, self-contained ecological visualization from P-V-C points.

Input format: [(x1, y1, z1), (x2, y2, z2), ...]
The program uses the project's equal-spaced 1..6 encoding as a MODELING CONVENTION.
It does not infer or assess a participant's psychological state.

No third-party Python packages are required.
"""

from __future__ import annotations

import argparse
import ast
import hashlib
import json
import math
from collections import Counter
from pathlib import Path
from typing import Any, Iterable

AXES = {
    "X": ["Self", "Family", "Friend", "Peer", "Group", "Stranger"],
    "Y": ["Belonging", "Respect", "Trust", "Honesty", "Freedom", "Care"],
    "Z": ["Connection", "Identity", "Reputation", "Security", "Opportunity", "Well-being"],
}

PERSON_ECOLOGY = {
    "Self": {"organism": "Lone oak", "kind": "oak", "note": "A solitary tree motif"},
    "Family": {"organism": "Wolf pack", "kind": "wolves", "note": "A small group motif"},
    "Friend": {"organism": "Deer herd", "kind": "deer", "note": "A companion herd motif"},
    "Peer": {"organism": "School of fish", "kind": "fish", "note": "A coordinated-school motif"},
    "Group": {"organism": "Bee / ant colony", "kind": "hive", "note": "A colony motif"},
    "Stranger": {"organism": "Migratory butterfly", "kind": "butterfly", "note": "A visiting / migratory motif"},
}

VALUE_ECOLOGY = {
    "Belonging": {"feature": "Connected root network", "kind": "roots", "color": "#e6c879"},
    "Respect": {"feature": "Tall canopy and shade", "kind": "canopy", "color": "#8dbf80"},
    "Trust": {"feature": "Symbiotic mushroom network", "kind": "fungi", "color": "#c9a5e8"},
    "Honesty": {"feature": "Clear water and stones", "kind": "water", "color": "#75cfe0"},
    "Freedom": {"feature": "Open clearing and moving leaves", "kind": "clearing", "color": "#e9da94"},
    "Care": {"feature": "Spring water and flowers", "kind": "flowers", "color": "#e7a5b7"},
}

CONSEQUENCE_ECOLOGY = {
    "Connection": {"feature": "Vines and bridges", "kind": "vines"},
    "Identity": {"feature": "Distinctive organism markings", "kind": "markings"},
    "Reputation": {"feature": "Visibility and camouflage", "kind": "visibility"},
    "Security": {"feature": "Stable ground and stone barriers", "kind": "stones"},
    "Opportunity": {"feature": "New shoots and emerging life", "kind": "sprouts"},
    "Well-being": {"feature": "Local growth-rate variation", "kind": "growth"},
}

MAX_EUCLIDEAN_DISTANCE = math.sqrt(5 * 5 * 3)


def validate_points(raw_points: Any) -> list[tuple[int, int, int]]:
    """Validate the supplied coordinate sequence without evaluating arbitrary code."""
    if not isinstance(raw_points, (list, tuple)) or not raw_points:
        raise ValueError("Points must be a non-empty list, e.g. [(1, 3, 1), (2, 3, 1)].")

    points: list[tuple[int, int, int]] = []
    for index, point in enumerate(raw_points, start=1):
        if not isinstance(point, (list, tuple)) or len(point) != 3:
            raise ValueError(f"Point {index} must contain exactly three values: (x, y, z).")
        coords: list[int] = []
        for axis, value in zip(("X", "Y", "Z"), point):
            if isinstance(value, bool) or not isinstance(value, (int, float)):
                raise ValueError(f"Point {index}, axis {axis}: use an integer from 1 to 6.")
            if not float(value).is_integer() or not 1 <= int(value) <= 6:
                raise ValueError(f"Point {index}, axis {axis}: value {value!r} is outside the 1..6 category encoding.")
            coords.append(int(value))
        points.append((coords[0], coords[1], coords[2]))
    return points


def safe_slope(numerator: int, denominator: int) -> float | None:
    if denominator == 0:
        return None
    return numerator / denominator


def calculate_metrics(points: list[tuple[int, int, int]]) -> dict[str, Any]:
    n = len(points)
    deltas: list[dict[str, Any]] = []
    lengths: list[float] = []
    turn_angles: list[dict[str, Any]] = []

    for i in range(n - 1):
        a, b = points[i], points[i + 1]
        d = tuple(b[j] - a[j] for j in range(3))
        length = math.sqrt(sum(v * v for v in d))
        lengths.append(length)
        direction = tuple((v / length) if length else 0.0 for v in d)
        axes_changed = {axis: int(d[j] != 0) for j, axis in enumerate(("X", "Y", "Z"))}
        magnitudes = {axis: abs(d[j]) for j, axis in enumerate(("X", "Y", "Z"))}
        dominant = "none" if length == 0 else ("XYZ"[max(range(3), key=lambda j: abs(d[j]))])
        deltas.append({
            "from_index": i + 1,
            "to_index": i + 2,
            "delta": list(d),
            "length": length,
            "length_normalized": length / MAX_EUCLIDEAN_DISTANCE,
            "direction": list(direction),
            "axis_changed": axes_changed,
            "axis_magnitudes": magnitudes,
            "dominant_axis": dominant,
            "slopes": {
                "Y_per_X": safe_slope(d[1], d[0]),
                "Z_per_X": safe_slope(d[2], d[0]),
                "Z_per_Y": safe_slope(d[2], d[1]),
            },
        })

    # Turn angle is measured between the incoming travel vector and outgoing travel vector.
    # 0 degrees = straight on; 180 degrees = reversal.
    for i in range(1, n - 1):
        incoming = tuple(points[i][j] - points[i - 1][j] for j in range(3))
        outgoing = tuple(points[i + 1][j] - points[i][j] for j in range(3))
        norm_in = math.sqrt(sum(v * v for v in incoming))
        norm_out = math.sqrt(sum(v * v for v in outgoing))
        if norm_in == 0 or norm_out == 0:
            angle = None
        else:
            dot = sum(incoming[j] * outgoing[j] for j in range(3))
            cosine = max(-1.0, min(1.0, dot / (norm_in * norm_out)))
            angle = math.degrees(math.acos(cosine))
        turn_angles.append({"point_index": i + 1, "angle_degrees": angle})

    means = [sum(p[j] for p in points) / n for j in range(3)]
    variances = [sum((p[j] - means[j]) ** 2 for p in points) / n for j in range(3)]
    ranges = [max(p[j] for p in points) - min(p[j] for p in points) for j in range(3)]
    axis_freq = {
        axis: dict(Counter(AXES[axis][p[j] - 1] for p in points))
        for j, axis in enumerate(("X", "Y", "Z"))
    }
    point_counts = Counter(points)
    edge_counts = Counter((points[i], points[i + 1]) for i in range(n - 1))
    valid_angles = [item["angle_degrees"] for item in turn_angles if item["angle_degrees"] is not None]

    return {
        "point_count": n,
        "segment_count": max(0, n - 1),
        "centroid": {axis: means[j] for j, axis in enumerate(("X", "Y", "Z"))},
        "variance": {axis: variances[j] for j, axis in enumerate(("X", "Y", "Z"))},
        "range": {axis: ranges[j] for j, axis in enumerate(("X", "Y", "Z"))},
        "total_path_length": sum(lengths),
        "mean_segment_length": (sum(lengths) / len(lengths)) if lengths else 0.0,
        "maximum_segment_length": max(lengths, default=0.0),
        "mean_turn_angle_degrees": (sum(valid_angles) / len(valid_angles)) if valid_angles else None,
        "category_frequencies": axis_freq,
        "unique_point_combinations": len(point_counts),
        "repeated_point_combinations": {" | ".join(map(str, k)): v for k, v in point_counts.items() if v > 1},
        "repeated_directed_edges": {f"{a}->{b}": v for (a, b), v in edge_counts.items() if v > 1},
        "segments": deltas,
        "turn_angles": turn_angles,
        "encoding_note": (
            "The 1..6 values are nominal category codes arranged at equal intervals for this baseline visualization. "
            "Distances, slopes, means, variances, and turns are therefore properties of the chosen encoding, "
            "not validated psychological measurements."
        ),
    }


def project_point(point: tuple[int, int, int], index: int, duplicate_rank: int = 0) -> dict[str, float]:
    """Project the chosen 3D ordinal embedding into the 2D canvas (a view, not a new metric)."""
    x, y, z = point
    px = 600 + (x - y) * 66
    py = 390 + (x + y - 7) * 29 - (z - 3.5) * 42
    # Separate exact repeats just enough that their points remain inspectable.
    if duplicate_rank:
        angle = duplicate_rank * 2.399963229728653
        radius = min(16.0, 3.2 * math.sqrt(duplicate_rank))
        px += math.cos(angle) * radius
        py += math.sin(angle) * radius
    return {"x": px, "y": py}


def build_ecosystem_data(points: list[tuple[int, int, int]]) -> dict[str, Any]:
    metrics = calculate_metrics(points)
    digest = hashlib.sha256(json.dumps(points, separators=(",", ":")).encode("utf-8")).hexdigest()
    seed = int(digest[:8], 16)

    # Assign a tiny deterministic offset to repeated exact coordinates.
    seen: Counter[tuple[int, int, int]] = Counter()
    point_records: list[dict[str, Any]] = []
    for i, p in enumerate(points):
        duplicate_rank = seen[p]
        seen[p] += 1
        screen = project_point(p, i, duplicate_rank)
        x_name, y_name, z_name = AXES["X"][p[0] - 1], AXES["Y"][p[1] - 1], AXES["Z"][p[2] - 1]
        point_records.append({
            "index": i + 1,
            "xyz": list(p),
            "screen": screen,
            "person": x_name,
            "value": y_name,
            "consequence": z_name,
        })

    people_count = Counter(AXES["X"][p[0] - 1] for p in points)
    value_count = Counter(AXES["Y"][p[1] - 1] for p in points)
    consequence_count = Counter(AXES["Z"][p[2] - 1] for p in points)

    def category_centers(field: str, counter: Counter[str], names: list[str]) -> list[dict[str, Any]]:
        result = []
        for name in names:
            group = [r for r in point_records if r[field] == name]
            if not group:
                continue
            result.append({
                "name": name,
                "count": counter[name],
                "x": sum(r["screen"]["x"] for r in group) / len(group),
                "y": sum(r["screen"]["y"] for r in group) / len(group),
            })
        return result

    species = category_centers("person", people_count, AXES["X"])
    value_patches = category_centers("value", value_count, AXES["Y"])
    consequence_patches = category_centers("consequence", consequence_count, AXES["Z"])

    segments = []
    for segment in metrics["segments"]:
        a = point_records[segment["from_index"] - 1]["screen"]
        b = point_records[segment["to_index"] - 1]["screen"]
        segments.append({**segment, "from": a, "to": b})

    turns = []
    for item in metrics["turn_angles"]:
        angle = item["angle_degrees"]
        if angle is not None and angle >= 75:
            turns.append({"index": item["point_index"], "angle_degrees": angle,
                          "position": point_records[item["point_index"] - 1]["screen"]})

    # Resource and interaction parameters are normalized design parameters, not health scores.
    n = len(points)
    frac = lambda counter, key: counter.get(key, 0) / n
    water_theme = min(1.0, 0.22 + 0.46 * (frac(value_count, "Honesty") + frac(consequence_count, "Security")))
    nutrient_theme = min(1.0, 0.22 + 0.42 * (frac(value_count, "Trust") + frac(value_count, "Care")))
    root_theme = min(1.0, 0.08 + 0.92 * (frac(value_count, "Belonging") + frac(value_count, "Trust") + frac(consequence_count, "Connection")))
    flower_theme = min(1.0, 0.08 + 0.92 * (frac(value_count, "Care") + frac(consequence_count, "Opportunity")))
    pollinator_theme = min(1.0, 0.08 + 0.92 * (frac(people_count, "Stranger") + frac(people_count, "Group")))

    long_events = [s for s in segments if s["length_normalized"] >= 0.60]
    return {
        "seed": seed,
        "points": point_records,
        "segments": segments,
        "turns": turns,
        "metrics": metrics,
        "species": species,
        "value_patches": value_patches,
        "consequence_patches": consequence_patches,
        "counts": {
            "person": dict(people_count),
            "value": dict(value_count),
            "consequence": dict(consequence_count),
        },
        "environment": {
            "water_theme": water_theme,
            "nutrient_theme": nutrient_theme,
            "root_theme": root_theme,
            "flower_theme": flower_theme,
            "pollinator_theme": pollinator_theme,
            "long_event_count": len(long_events),
            "high_turn_count": len(turns),
        },
        "mapping": {
            "person": PERSON_ECOLOGY,
            "value": VALUE_ECOLOGY,
            "consequence": CONSEQUENCE_ECOLOGY,
        },
    }


def render_html(data: dict[str, Any], template_path: Path) -> str:
    template = template_path.read_text(encoding="utf-8")
    payload = json.dumps(data, separators=(",", ":"), ensure_ascii=False).replace("</", "<\\/")
    return template.replace("__ECOSYSTEM_DATA__", payload)


def read_points(args: argparse.Namespace, base_dir: Path) -> list[tuple[int, int, int]]:
    if args.points:
        try:
            raw = ast.literal_eval(args.points)
        except (ValueError, SyntaxError) as exc:
            raise ValueError("Could not parse --points. Use a Python-style list of triples.") from exc
        return validate_points(raw)

    input_path = Path(args.input) if args.input else base_dir / "points.json"
    if input_path.exists():
        raw = json.loads(input_path.read_text(encoding="utf-8"))
        if isinstance(raw, dict) and "points" in raw:
            raw = raw["points"]
        return validate_points(raw)

    raise FileNotFoundError(f"No input file found at {input_path}. Create points.json or pass --points.")


def main() -> int:
    parser = argparse.ArgumentParser(description="Generate a procedural ecosystem from a sequence of P-V-C graph points.")
    parser.add_argument("--input", help="JSON file containing a list of (x,y,z) triples (default: points.json).")
    parser.add_argument("--points", help='Inline points, e.g. "[(1,3,1),(2,3,1),(4,2,5)]".')
    parser.add_argument("--output", default="ecosystem.html", help="Output HTML path (default: ecosystem.html).")
    parser.add_argument("--metrics", default="ecosystem_metrics.json", help="Output metrics JSON path (default: ecosystem_metrics.json).")
    args = parser.parse_args()

    base_dir = Path(__file__).resolve().parent
    try:
        points = read_points(args, base_dir)
        data = build_ecosystem_data(points)
        template_path = base_dir / "viewer_template.html"
        if not template_path.exists():
            raise FileNotFoundError(f"Missing viewer template: {template_path}")
        html_text = render_html(data, template_path)
        output_path = Path(args.output).resolve()
        metrics_path = Path(args.metrics).resolve()
        output_path.parent.mkdir(parents=True, exist_ok=True)
        metrics_path.parent.mkdir(parents=True, exist_ok=True)
        output_path.write_text(html_text, encoding="utf-8")
        metrics_path.write_text(json.dumps(data["metrics"], indent=2, ensure_ascii=False), encoding="utf-8")
        print(f"Generated ecosystem: {output_path}")
        print(f"Generated metrics:   {metrics_path}")
        print(f"Points: {len(points)} | Segments: {max(0, len(points)-1)} | Unique point combinations: {data['metrics']['unique_point_combinations']}")
        print("Note: all ecological correspondences are explicit design metaphors; no mental-health assessment is performed.")
        return 0
    except (ValueError, FileNotFoundError, json.JSONDecodeError) as exc:
        parser.error(str(exc))
        return 2


if __name__ == "__main__":
    raise SystemExit(main())
