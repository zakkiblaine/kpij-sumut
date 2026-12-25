"""Extract the route linework and LINKID attributes from a PolyLineZ SHP."""

from __future__ import annotations

import json
import struct
import sys
from pathlib import Path


def read_dbf(path: Path) -> list[dict[str, str]]:
    data = path.with_suffix(".dbf").read_bytes()
    count = struct.unpack_from("<I", data, 4)[0]
    header_size = struct.unpack_from("<H", data, 8)[0]
    record_size = struct.unpack_from("<H", data, 10)[0]
    fields: list[tuple[str, int]] = []
    offset = 32
    while data[offset] != 0x0D:
        name = data[offset : offset + 11].split(b"\0", 1)[0].decode("ascii", "ignore")
        width = data[offset + 16]
        fields.append((name, width))
        offset += 32
    records = []
    for row in range(count):
        record = data[header_size + row * record_size : header_size + (row + 1) * record_size]
        if not record or record[0:1] == b"*":
            records.append({})
            continue
        cursor = 1
        values = {}
        for name, width in fields:
            values[name] = record[cursor : cursor + width].decode("cp1252", "ignore").strip()
            cursor += width
        records.append(values)
    return records


def simplify(points: list[tuple[float, float]], tolerance: float) -> list[tuple[float, float]]:
    if len(points) < 3:
        return points
    keep = {0, len(points) - 1}
    pending = [(0, len(points) - 1)]
    while pending:
        start, end = pending.pop()
        ax, ay = points[start]
        bx, by = points[end]
        dx, dy = bx - ax, by - ay
        denom = dx * dx + dy * dy
        furthest, max_distance = None, tolerance * tolerance
        for index in range(start + 1, end):
            px, py = points[index]
            if denom:
                t = max(0.0, min(1.0, ((px - ax) * dx + (py - ay) * dy) / denom))
                qx, qy = ax + t * dx, ay + t * dy
            else:
                qx, qy = ax, ay
            distance = (px - qx) ** 2 + (py - qy) ** 2
            if distance > max_distance:
                furthest, max_distance = index, distance
        if furthest is not None:
            keep.add(furthest)
            pending.extend(((start, furthest), (furthest, end)))
    return [points[i] for i in sorted(keep)]


def extract_features(path: Path, tolerance: float = 0.00008) -> list[dict]:
    path = Path(path)
    shp = path.read_bytes()
    if struct.unpack_from(">i", shp, 0)[0] != 9994:
        raise ValueError("Invalid shapefile header")
    attributes = read_dbf(path)
    features = []
    offset = 100
    while offset + 8 <= len(shp):
        content_size = struct.unpack_from(">i", shp, offset + 4)[0] * 2
        content = memoryview(shp)[offset + 8 : offset + 8 + content_size]
        offset += 8 + content_size
        if len(content) < 44:
            continue
        shape_type = struct.unpack_from("<i", content, 0)[0]
        if shape_type == 0:
            continue
        if shape_type not in (3, 13, 23):
            raise ValueError(f"Unsupported shape type: {shape_type}")
        part_count, point_count = struct.unpack_from("<II", content, 36)
        part_offsets = struct.unpack_from(f"<{part_count}I", content, 44)
        points_offset = 44 + 4 * part_count
        raw_points = [struct.unpack_from("<dd", content, points_offset + i * 16) for i in range(point_count)]
        parts = []
        for i, start in enumerate(part_offsets):
            end = part_offsets[i + 1] if i + 1 < part_count else point_count
            simplified = simplify(raw_points[start:end], tolerance)
            if len(simplified) >= 2:
                parts.append([[round(lon, 5), round(lat, 5)] for lon, lat in simplified])
        attr = attributes[len(features)] if len(features) < len(attributes) else {}
        route_id = str(attr.get("LINKID", "")).strip()
        if route_id and parts:
            features.append({"id": route_id, "name": attr.get("LINK_NAME", ""), "parts": parts})
    return features


def main() -> None:
    shp_path = Path(sys.argv[1])
    output_path = Path(sys.argv[2])
    features = extract_features(shp_path)
    output_path.write_text("window.ROAD_GEOMETRY=" + json.dumps(features, separators=(",", ":")) + ";\n", encoding="utf-8")
    print(f"Wrote {len(features)} unique route features to {output_path}")
    print(f"Total simplified coordinates: {sum(len(part) for f in features for part in f['parts'])}")


if __name__ == "__main__":
    main()
