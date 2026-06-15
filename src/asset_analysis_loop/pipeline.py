from __future__ import annotations

import csv
from pathlib import Path


OPINION_SCORE = {
    "positive": 1.0,
    "neutral": 0.0,
    "negative": -1.0,
}

RISK_PENALTY = {
    "low": 0.0,
    "medium": 0.2,
    "high": 0.5,
}


def read_rows(path: Path) -> list[dict[str, str]]:
    with path.open("r", encoding="utf-8-sig", newline="") as handle:
        return list(csv.DictReader(handle))


def write_rows(path: Path, rows: list[dict[str, object]]) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    if not rows:
        path.write_text("", encoding="utf-8")
        return

    with path.open("w", encoding="utf-8", newline="") as handle:
        writer = csv.DictWriter(handle, fieldnames=list(rows[0].keys()))
        writer.writeheader()
        writer.writerows(rows)


def normalize(rows: list[dict[str, str]]) -> list[dict[str, object]]:
    normalized: list[dict[str, object]] = []
    for row in rows:
        normalized.append(
            {
                "run_date": row.get("run_date", "").strip(),
                "source_id": row.get("source_id", "").strip().upper(),
                "asset_id": row.get("asset_id", "").strip().upper(),
                "report_date": row.get("report_date", "").strip(),
                "opinion": row.get("opinion", "").strip().lower(),
                "current_value": _to_float(row.get("current_value", "")),
                "target_value": _to_float(row.get("target_value", "")),
                "signal_count": int(_to_float(row.get("signal_count", "0"))),
                "risk_flag": row.get("risk_flag", "").strip().lower(),
            }
        )
    return normalized


def build_features(rows: list[dict[str, object]]) -> list[dict[str, object]]:
    featured: list[dict[str, object]] = []
    for row in rows:
        current_value = float(row["current_value"])
        target_value = float(row["target_value"])
        upside_ratio = (target_value - current_value) / current_value if current_value else 0.0
        signal_score = min(float(row["signal_count"]) / 5.0, 1.0)
        opinion_score = OPINION_SCORE.get(str(row["opinion"]), 0.0)
        risk_penalty = RISK_PENALTY.get(str(row["risk_flag"]), 0.3)

        featured.append(
            {
                **row,
                "upside_ratio": round(upside_ratio, 4),
                "opinion_score": opinion_score,
                "signal_score": round(signal_score, 4),
                "risk_penalty": risk_penalty,
            }
        )
    return featured


def rank_assets(rows: list[dict[str, object]]) -> list[dict[str, object]]:
    ranked: list[dict[str, object]] = []
    for row in rows:
        score = (
            float(row["upside_ratio"]) * 2.0
            + float(row["opinion_score"]) * 0.7
            + float(row["signal_score"]) * 0.5
            - float(row["risk_penalty"])
        )
        ranked.append({**row, "analysis_score": round(score, 4)})

    return sorted(ranked, key=lambda item: float(item["analysis_score"]), reverse=True)


def write_report(path: Path, rows: list[dict[str, object]]) -> None:
    lines = [
        "# Synthetic Asset Review",
        "",
        "Top ranked synthetic assets are listed for human review.",
        "",
        "| Rank | Asset ID | Source ID | Score | Opinion | Risk |",
        "| ---: | --- | --- | ---: | --- | --- |",
    ]
    for index, row in enumerate(rows, start=1):
        lines.append(
            "| {rank} | {asset_id} | {source_id} | {score} | {opinion} | {risk} |".format(
                rank=index,
                asset_id=row["asset_id"],
                source_id=row["source_id"],
                score=row["analysis_score"],
                opinion=row["opinion"],
                risk=row["risk_flag"],
            )
        )

    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text("\n".join(lines) + "\n", encoding="utf-8")


def run_loop(input_path: Path, out_dir: Path) -> dict[str, Path]:
    raw_rows = read_rows(input_path)
    normalized = normalize(raw_rows)
    features = build_features(normalized)
    ranked = rank_assets(features)

    outputs = {
        "normalized": out_dir / "normalized.csv",
        "features": out_dir / "features.csv",
        "ranked": out_dir / "ranked_assets.csv",
        "report": out_dir / "review_report.md",
    }
    write_rows(outputs["normalized"], normalized)
    write_rows(outputs["features"], features)
    write_rows(outputs["ranked"], ranked)
    write_report(outputs["report"], ranked)
    return outputs


def _to_float(value: str) -> float:
    try:
        return float(str(value).replace(",", "").strip())
    except ValueError:
        return 0.0
