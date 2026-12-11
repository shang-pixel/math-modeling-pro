"""Fast single-command QA auditor for mathematical modeling papers.

Checks four dimensions in one deterministic pass (<2 s):
1. De-AI & Academic Restraint: flags Chinese/English hype phrases, decorative em-dashes,
   workflow/file path leaks, mixed-language reference typos, and excessive bold-bullet triplets.
2. Layout & Markup Hygiene: flags full-border boxed HTML tables (non-booktabs) and leaked
   raw Markdown syntax.
3. PDF Geometry & Format Compliance (via PyMuPDF / pymupdf): A4 dimensions, margins >= 2.5 cm,
   file size <= 20 MB, blank pages, footer pagination, and main-body page limit.
4. Frozen Numbers Parity: checks that key metrics from `frozen_numbers.json` appear in prose.
"""

from __future__ import annotations

import argparse
import json
import re
import sys
from pathlib import Path
from typing import Any

CM_TO_PT = 72.0 / 2.54
A4_W_PT = 595.28
A4_H_PT = 841.89

ZH_HYPE_PATTERNS = [
    ("hype", r"极速|骤降|锐减|完美|一举攻克|深度赋能|全面系统|突破性|至关重要|极具价值"),
    ("meta_filler", r"值得注意的是|不难发现|需要强调的是|显而易见|综上所述|总而言之|众所周知"),
    ("mixed_ref_typo", r"(?:Springer|IEEE|ACM|Elsevier|Wiley)出版社"),
    ("workflow_leak", r"frozen_numbers\.json|RESULTS_REPORT\.md|ANALYSIS_MODELING_REPORT\.md|scripts/run_|results/[a-z0-9_]+\.(?:json|csv)"),
]

EN_HYPE_PATTERNS = [
    ("en_ai_tell", r"\b(?:delve|underscore|pivotal|tapestry|testament|paramount|seamless|groundbreaking)\b"),
    ("en_filler", r"\b(?:paves the way|sheds light on|bridges the gap|it is worth noting that|extensive experiments)\b"),
]


def strip_appendix_for_prose_scan(text: str, ext: str) -> str:
    """Avoid flagging code listings inside appendices during prose De-AI scans."""
    if ext == ".html":
        idx = text.find('class="appendix-section"')
        if idx != -1:
            return text[:idx]
    elif ext == ".tex":
        idx = text.find(r"\appendix")
        if idx != -1:
            return text[:idx]
    elif ext == ".md":
        m = re.search(r"^#{1,2}\s*附录", text, re.M)
        if m:
            return text[: m.start()]
    return text


def strip_markup(text: str, ext: str) -> str:
    if ext == ".html":
        no_style = re.sub(r"<style.*?</style>|<script.*?</script>", " ", text, flags=re.S | re.I)
        return re.sub(r"<[^>]+>", " ", no_style)
    if ext == ".tex":
        # Strip LaTeX line comments (unescaped %) so template comments are not flagged as prose
        return re.sub(r"(?<!\\)%[^\n]*", "", text)
    return text


def audit_source(source_path: Path) -> dict[str, Any]:
    raw = source_path.read_text(encoding="utf-8-sig", errors="replace")
    ext = source_path.suffix.lower()
    body_raw = strip_appendix_for_prose_scan(raw, ext)
    prose = strip_markup(body_raw, ext)

    findings: list[dict[str, Any]] = []

    for cat, pat in ZH_HYPE_PATTERNS + EN_HYPE_PATTERNS:
        matches = list(re.finditer(pat, prose, flags=re.I))
        if matches:
            samples = list(dict.fromkeys(m.group(0) for m in matches))[:8]
            findings.append(
                {
                    "severity": "error" if cat in ("mixed_ref_typo", "workflow_leak") else "warn",
                    "category": cat,
                    "count": len(matches),
                    "samples": samples,
                }
            )

    # Decorative em-dash density check
    em_dashes = re.findall(r"——|—", prose)
    if len(em_dashes) > 6:
        findings.append(
            {
                "severity": "warn",
                "category": "em_dash_overuse",
                "count": len(em_dashes),
                "samples": ["—— / —"],
            }
        )

    # Consecutive bold-lead bullet triplets in HTML/MD
    bold_bullets = re.findall(r"(?:<li>\s*<strong>[^<]{2,20}</strong>\s*[：:])|(?:^\s*[-*\d.]+\s*\*\*[^*]{2,20}\*\*\s*[：:])", body_raw, flags=re.M)
    if len(bold_bullets) >= 8:
        findings.append(
            {
                "severity": "warn",
                "category": "bold_bullet_template",
                "count": len(bold_bullets),
                "samples": [b.strip()[:30] for b in bold_bullets[:4]],
            }
        )

    # HTML non-booktabs full-grid table check
    if ext == ".html":
        if re.search(r"th\s*,\s*td\s*\{[^}]*border\s*:\s*[^;]*solid", raw, flags=re.S | re.I):
            findings.append(
                {
                    "severity": "warn",
                    "category": "non_booktabs_grid_table",
                    "count": 1,
                    "samples": ["th, td { border: ... solid } (prefer booktabs three-line tables)"],
                }
            )
        if re.search(r"class=[\"']eq-row[\"']", raw) and "katex" not in raw.lower() and "mathjax" not in raw.lower():
            findings.append(
                {
                    "severity": "warn",
                    "category": "unicode_math_without_tex_renderer",
                    "count": 1,
                    "samples": ["HTML equations found without KaTeX/MathJax rendering"],
                }
            )

    # Raw Markdown leakage in HTML/LaTeX
    if ext in (".html", ".tex"):
        md_leak = re.findall(r"(?:\*\*[^*\n]{2,30}\*\*)|(?:^#{2,4}\s+\S)", prose, flags=re.M)
        if md_leak:
            findings.append(
                {
                    "severity": "error",
                    "category": "raw_markdown_leak",
                    "count": len(md_leak),
                    "samples": md_leak[:5],
                }
            )

    return {"source": str(source_path), "body_chars": len(prose), "findings": findings}


def audit_pdf(
    pdf_path: Path,
    min_margin_cm: float = 2.5,
    max_body_pages: int = 30,
    max_size_mb: float = 20.0,
) -> dict[str, Any]:
    size_bytes = pdf_path.stat().st_size
    size_mb = size_bytes / (1024.0 * 1024.0)
    errors: list[str] = []
    warnings: list[str] = []

    if size_mb > max_size_mb:
        errors.append(f"PDF size {size_mb:.2f} MB exceeds {max_size_mb:.1f} MB limit")

    try:
        import pymupdf as fitz  # type: ignore
    except ImportError:
        try:
            import fitz  # type: ignore
        except ImportError:
            return {
                "pdf": str(pdf_path),
                "size_mb": round(size_mb, 3),
                "errors": errors,
                "warnings": warnings + ["pymupdf not installed; skipped geometry check"],
            }

    min_margin_pt = min_margin_cm * CM_TO_PT
    doc = fitz.open(str(pdf_path))
    total_pages = len(doc)
    appendix_page: int | None = None
    blank_pages: list[int] = []
    non_a4_pages: list[int] = []
    min_left = min_right = min_top = min_bottom = 9999.0
    margin_violations: list[str] = []
    missing_page_nums: list[int] = []

    for idx in range(total_pages):
        pno = idx + 1
        page = doc[idx]
        rect = page.rect
        if abs(rect.width - A4_W_PT) > 4.0 or abs(rect.height - A4_H_PT) > 4.0:
            non_a4_pages.append(pno)

        text = page.get_text("text")
        if not text.strip() and not page.get_images():
            blank_pages.append(pno)

        if appendix_page is None and pno > 1:
            if re.search(r"(?:^|\n)\s*附\s*录(?:\s|$|[A-Z一二三])", text):
                appendix_page = pno

        # Check footer page number near bottom center
        words = page.get_text("words")
        found_num = False
        for x0, y0, x1, y1, w, *_ in words:
            if w.strip() == str(pno) and y0 > rect.height - 85.0:
                cx = 0.5 * (x0 + x1)
                if abs(cx - rect.width / 2.0) <= 35.0:
                    found_num = True
                    break
        if not found_num:
            missing_page_nums.append(pno)

        # Measure content margins excluding centered footer page number
        blocks = page.get_text("blocks")
        for b in blocks:
            bx0, by0, bx1, by1, btxt = b[0], b[1], b[2], b[3], b[4]
            if not str(btxt).strip():
                continue
            if str(btxt).strip() == str(pno) and by0 > rect.height - 85.0:
                continue
            min_left = min(min_left, bx0)
            min_right = min(min_right, rect.width - bx1)
            min_top = min(min_top, by0)
            min_bottom = min(min_bottom, rect.height - by1)
            if (
                bx0 < min_margin_pt - 1.0
                or (rect.width - bx1) < min_margin_pt - 1.0
                or by0 < min_margin_pt - 1.0
                or (rect.height - by1) < min_margin_pt - 1.0
            ):
                if len(margin_violations) < 10:
                    margin_violations.append(
                        f"p.{pno} L={bx0:.1f} R={rect.width-bx1:.1f} T={by0:.1f} B={rect.height-by1:.1f} pt"
                    )

    doc.close()

    # Body pages exclude page 1 (Abstract) and Appendix
    body_pages = (appendix_page - 2) if appendix_page is not None else max(0, total_pages - 1)
    if body_pages > max_body_pages:
        errors.append(f"Body pages {body_pages} exceeds limit {max_body_pages}")
    if non_a4_pages:
        errors.append(f"Non-A4 pages detected: {non_a4_pages[:10]}")
    if blank_pages:
        warnings.append(f"Blank pages detected: {blank_pages[:10]}")
    if margin_violations:
        errors.append(f"Margins < {min_margin_cm} cm ({min_margin_pt:.1f} pt): {margin_violations[:5]}")
    if missing_page_nums:
        warnings.append(f"Missing centered footer page number on pages: {missing_page_nums[:10]}")
    if appendix_page is not None and (total_pages - appendix_page + 1) > 40:
        warnings.append(
            f"Appendix is very long ({total_pages - appendix_page + 1} pages); "
            "consider keeping full raw code in 支撑材料.zip and concise core listings in PDF."
        )

    return {
        "pdf": str(pdf_path),
        "size_mb": round(size_mb, 3),
        "total_pages": total_pages,
        "body_pages": body_pages,
        "appendix_start_page": appendix_page,
        "min_margins_pt": {
            "left": round(min_left, 2),
            "right": round(min_right, 2),
            "top": round(min_top, 2),
            "bottom": round(min_bottom, 2),
        },
        "errors": errors,
        "warnings": warnings,
    }


def _collect_numbers(obj: Any, prefix: str = "") -> list[tuple[str, str]]:
    out: list[tuple[str, str]] = []
    if isinstance(obj, dict):
        for k, v in obj.items():
            out.extend(_collect_numbers(v, f"{prefix}.{k}" if prefix else str(k)))
    elif isinstance(obj, (int, float)) and not isinstance(obj, bool):
        out.append((prefix, f"{obj:.2f}" if isinstance(obj, float) else str(obj)))
    return out


def audit_frozen(source_path: Path, frozen_path: Path) -> dict[str, Any]:
    raw = source_path.read_text(encoding="utf-8-sig", errors="replace")
    prose = strip_markup(raw, source_path.suffix.lower())
    data = json.loads(frozen_path.read_text(encoding="utf-8-sig"))
    pairs = _collect_numbers(data)
    matched = [k for k, v in pairs if v in prose]
    return {
        "frozen": str(frozen_path),
        "numeric_keys": len(pairs),
        "matched_exact_2dp": len(matched),
    }


def main() -> int:
    parser = argparse.ArgumentParser(description="Single-command audit for math modeling papers.")
    parser.add_argument("--source", type=Path, help="Path to paper source (.tex, .html, .md, .typ)")
    parser.add_argument("--pdf", type=Path, help="Path to compiled PDF paper")
    parser.add_argument("--frozen", type=Path, help="Optional path to frozen_numbers.json")
    parser.add_argument("--max-body-pages", type=int, default=30)
    parser.add_argument("--min-margin-cm", type=float, default=2.5)
    parser.add_argument("--max-size-mb", type=float, default=20.0)
    parser.add_argument("--json", action="store_true", help="Emit JSON output")
    args = parser.parse_args()

    report: dict[str, Any] = {}
    hard_errors = 0

    if args.source:
        src_res = audit_source(args.source)
        report["source_audit"] = src_res
        hard_errors += sum(1 for f in src_res["findings"] if f["severity"] == "error")

    if args.pdf:
        pdf_res = audit_pdf(
            args.pdf,
            min_margin_cm=args.min_margin_cm,
            max_body_pages=args.max_body_pages,
            max_size_mb=args.max_size_mb,
        )
        report["pdf_audit"] = pdf_res
        hard_errors += len(pdf_res.get("errors", []))

    if args.source and args.frozen:
        report["frozen_audit"] = audit_frozen(args.source, args.frozen)

    if args.json:
        print(json.dumps(report, ensure_ascii=False, indent=2))
    else:
        print(json.dumps(report, ensure_ascii=False, indent=2))

    return 1 if hard_errors > 0 else 0


if __name__ == "__main__":
    raise SystemExit(main())
