import csv
from pathlib import Path

# src/pdf_ocr_stamper/manifest.py

def parse_page_range(s, total_pages: int):
    """
    Convierte '1,3-5' en [1, 3, 4, 5] (1-based).
    Si s es None/vacío/malformado -> [total_pages] (última página).
    """
    if total_pages <= 0:
        return []

    if s is None:
        return [total_pages]

    s = str(s).strip()
    if s == "":
        return [total_pages]

    pages = set()
    try:
        for token in s.split(","):
            token = token.strip()
            if not token:
                continue
            if "-" in token:
                start_str, end_str = token.split("-", 1)
                start_str = start_str.strip()
                end_str = end_str.strip()
                if not start_str:
                    continue
                i = max(1, int(start_str))
                j = total_pages if end_str == "" else max(1, int(end_str))
                if i > j:
                    i, j = j, i
                for p in range(i, min(j, total_pages) + 1):
                    pages.add(p)
            else:
                p = max(1, min(total_pages, int(token)))
                pages.add(p)
    except Exception:
        # Cualquier error de parseo -> última página
        return [total_pages]

    return sorted(pages) if pages else [total_pages]

def load_manifest(path: str | None):
    if not path:
        return {}
    p = Path(path)
    if not p.exists():
        raise FileNotFoundError(f"manifest.csv no encontrado: {p}")
    per_file: dict[str, list[dict]] = {}
    with p.open("r", newline="", encoding="utf-8") as f:
        reader = csv.DictReader(f)
        for row in reader:
            fname = (row.get("filename") or "").strip().lower()
            if not fname:
                continue
            per_file.setdefault(fname, []).append(row)
    return per_file
