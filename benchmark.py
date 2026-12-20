"""Standalone reproducible benchmark comparing plain pypdf text vs pdfplumber booktabs extraction on arXiv 1706.03762."""
from __future__ import annotations

import io
import time
import httpx
import pdfplumber
from pypdf import PdfReader


def main() -> None:
    print("Downloading arXiv 1706.03762 (Attention Is All You Need)...")
    data = httpx.get("https://arxiv.org/pdf/1706.03762.pdf", follow_redirects=True, timeout=30).content
    pages = [6, 8, 9]

    # 1. Plain pypdf
    t0 = time.perf_counter()
    reader = PdfReader(io.BytesIO(data))
    plain = "\n\n".join((reader.pages[p - 1].extract_text() or "").strip() for p in pages)
    plain_ms = (time.perf_counter() - t0) * 1000
    print(f"Plain pypdf : {len(plain)} chars | 0 structured tables | {plain_ms:.1f} ms")

    # 2. Horizontal-rule clustered booktabs detection via pdfplumber
    t0 = time.perf_counter()
    found_tables = 0
    with pdfplumber.open(io.BytesIO(data)) as pdf:
        for p in pages:
            page = pdf.pages[p - 1]
            h_rules = sorted(
                [e for e in page.edges if e.get("orientation") == "h" and (e["x1"] - e["x0"]) >= 80],
                key=lambda r: float(r["top"]),
            )
            clusters: list[list[dict]] = []
            for r in h_rules:
                placed = False
                for c in clusters:
                    cx0 = min(float(x["x0"]) for x in c)
                    cx1 = max(float(x["x1"]) for x in c)
                    if abs(float(r["x0"]) - cx0) <= 18 and abs(float(r["x1"]) - cx1) <= 18 and (float(r["top"]) - float(c[-1]["top"])) <= 260:
                        c.append(r)
                        placed = True
                        break
                if not placed:
                    clusters.append([r])
            for c in clusters:
                ys = sorted(set(round(float(x["top"]), 1) for x in c))
                if len(ys) < 3:
                    continue
                bbox = (
                    max(0, min(float(x["x0"]) for x in c) - 4),
                    max(0, ys[0] - 2),
                    min(page.width, max(float(x["x1"]) for x in c) + 4),
                    min(page.height, ys[-1] + 2),
                )
                tbls = page.within_bbox(bbox).find_tables(
                    {"vertical_strategy": "text", "horizontal_strategy": "text", "min_words_vertical": 2, "min_words_horizontal": 2, "snap_x_tolerance": 5}
                )
                if tbls:
                    found_tables += 1
    struct_ms = (time.perf_counter() - t0) * 1000
    print(f"Booktabs 3-tier : {found_tables} structured tables extracted | {struct_ms:.1f} ms")


if __name__ == "__main__":
    main()
