from __future__ import annotations

import json
import re
from pathlib import Path

import openpyxl

ROOT = Path("D:/Hermes ai")
OUTPUT = Path(__file__).with_name("stripmap-video-links.js")
URL_RE = re.compile(r"https?://(?:www\.)?(?:youtu\.be/|youtube\.com/)[^\s]+", re.I)
SEG_RE = re.compile(r"\[\s*SEG\s*(\d+)\s*\]", re.I)
ROUTE_RE = re.compile(r"^\s*(\d{5,7})\b")


def parse_lane_cell(value: object, lane: str) -> list[dict[str, str]]:
    text = str(value or "").strip()
    if not text or text in {"-", "—"}:
        return []
    result = []
    for line in text.splitlines():
        match = URL_RE.search(line)
        if not match:
            continue
        url = match.group(0).rstrip(")]},.;")
        segment = SEG_RE.search(line)
        label = f"{lane} · Seg {segment.group(1)}" if segment else lane
        result.append({"lane": lane, "label": label, "url": url})
    return result


def route_id_from_row(row: tuple, semester: str) -> str | None:
    code = row[2] if len(row) > 2 else None
    if semester == "sem1" and code is not None:
        return str(code).strip()
    name = str(row[1] or "") if len(row) > 1 else ""
    match = ROUTE_RE.match(name)
    if match:
        return match.group(1)
    if code is not None and isinstance(code, (int, float)):
        return str(int(code)).zfill(5)
    return str(code).strip() if code is not None else None


def extract() -> dict[str, dict[str, dict[str, list[dict[str, str]]]]]:
    result = {"sem1": {}, "sem2": {}}
    for semester in ("sem1", "sem2"):
        workbook_path = ROOT / f"link video {semester.replace('sem', 'sem ')} 2026.xlsx"
        wb = openpyxl.load_workbook(workbook_path, read_only=True, data_only=True)
        sheet = wb["Sheet1"]
        for row in sheet.iter_rows(min_row=3, values_only=True):
            route_id = route_id_from_row(row, semester)
            if not route_id:
                continue
            lanes = result[semester].setdefault(route_id, {"L1": [], "R1": []})
            for lane, column in (("L1", 5), ("R1", 6)):
                lanes[lane].extend(parse_lane_cell(row[column] if len(row) > column else None, lane))
        wb.close()
    return result


if __name__ == "__main__":
    data = extract()
    OUTPUT.write_text("window.STRIPMAP_VIDEOS=" + json.dumps(data, ensure_ascii=False, separators=(",", ":")) + ";\n", encoding="utf-8")
    for semester, routes in data.items():
        count = sum(len(items) for lanes in routes.values() for items in lanes.values())
        print(f"{semester}: routes={len(routes)} links={count}")
