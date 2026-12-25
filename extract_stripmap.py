from __future__ import annotations

import json
import re
import zipfile
import xml.etree.ElementTree as ET
from pathlib import Path

SOURCE = Path("D:/Hermes ai/Stripmap 2026 master 211226.xlsx")
OUTPUT = Path(__file__).with_name("stripmap-data.js")
NS = {
    "main": "http://schemas.openxmlformats.org/spreadsheetml/2006/main",
    "rel": "http://schemas.openxmlformats.org/officeDocument/2006/relationships",
}


def col_index(ref: str) -> int:
    letters = re.match(r"[A-Z]+", ref).group(0)
    value = 0
    for ch in letters:
        value = value * 26 + ord(ch) - 64
    return value - 1


def read_text_cell(cell: ET.Element, shared: list[str]) -> str:
    value = cell.find("main:v", NS)
    if value is None or value.text is None:
        inline = cell.find("main:is", NS)
        return "" if inline is None else "".join(t.text or "" for t in inline.findall(".//main:t", NS))
    text = value.text
    if cell.attrib.get("t") == "s":
        return shared[int(text)]
    return text


def number(value: str) -> float | None:
    try:
        result = float(value)
    except (TypeError, ValueError):
        return None
    return result if result == result and abs(result) != float("inf") else None


def extract() -> dict[str, list[dict[str, object]]]:
    result: dict[str, list[dict[str, object]]] = {"sem1": [], "sem2": []}
    with zipfile.ZipFile(SOURCE) as book:
        shared_root = ET.fromstring(book.read("xl/sharedStrings.xml"))
        shared = ["".join(t.text or "" for t in item.findall(".//main:t", NS)) for item in shared_root.findall("main:si", NS)]
        workbook = ET.fromstring(book.read("xl/workbook.xml"))
        rels_root = ET.fromstring(book.read("xl/_rels/workbook.xml.rels"))
        rels = {item.attrib["Id"]: item.attrib["Target"] for item in rels_root}
        sheet_names = {"IRI SEM 1 26 N": "sem1", "IRI SEM 2 26": "sem2"}
        paths = {}
        for sheet in workbook.findall(".//main:sheet", NS):
            name = sheet.attrib["name"]
            if name in sheet_names:
                target = rels[sheet.attrib[f"{{{NS['rel']}}}id"]].lstrip("/")
                paths[sheet_names[name]] = target if target.startswith("xl/") else "xl/" + target

        for semester, path in paths.items():
            root = ET.fromstring(book.read(path))
            rows = root.findall(".//main:sheetData/main:row", NS)
            if not rows:
                continue
            headers = {}
            for cell in rows[0].findall("main:c", NS):
                headers[read_text_cell(cell, shared).strip().lower()] = col_index(cell.attrib["r"])
            required = ["linkid", "from_sta", "to_sta", "lane_code"]
            iri_col = next((headers[k] for k in ("iri", "iri s2") if k in headers), None)
            if any(key not in headers for key in required) or iri_col is None:
                raise ValueError(f"Required IRI columns missing in {path}: {headers}")
            for row in rows[1:]:
                cells = [""] * (max(headers.values()) + 1)
                for cell in row.findall("main:c", NS):
                    idx = col_index(cell.attrib["r"])
                    if idx < len(cells):
                        cells[idx] = read_text_cell(cell, shared)
                link = cells[headers["linkid"]].strip()
                lane = cells[headers["lane_code"]].strip().upper()
                sta_from = number(cells[headers["from_sta"]])
                sta_to = number(cells[headers["to_sta"]])
                iri = number(cells[iri_col])
                if not link or lane not in {"L1", "L2", "L3", "R1", "R2", "R3"} or sta_from is None or sta_to is None:
                    continue
                result[semester].append({"link": link, "from": sta_from, "to": sta_to, "lane": lane, "iri": iri})
    for semester in result:
        result[semester].sort(key=lambda item: (str(item["link"]), str(item["lane"]), float(item["from"])))
    return result


if __name__ == "__main__":
    data = extract()
    OUTPUT.write_text("window.STRIPMAP_DATA=" + json.dumps(data, ensure_ascii=False, separators=(",", ":")) + ";\n", encoding="utf-8")
    print(f"Wrote {OUTPUT.name}: sem1={len(data['sem1']):,}, sem2={len(data['sem2']):,} records")
    for semester in data:
        selected = [x for x in data[semester] if x["link"] == "03002"]
        print(f"{semester} · 03002: {len(selected):,} records; lanes={sorted({x['lane'] for x in selected})}")
