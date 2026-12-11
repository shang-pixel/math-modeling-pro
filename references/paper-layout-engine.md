# Paper Layout & Typography Engine Guide

Goal: Make every competition paper look like a **National First Prize LaTeX publication** — airy margins, true three-line tables (`booktabs`), crisp mathematical typography, structural flowcharts, balanced page density, and zero "web-print" artifacts.

## 1. Three-Tier Layout Engine Cascade

Probe available tools once at the start of Phase 4 (`xelatex`, `typst`, `msedge.exe`/`chrome.exe`):

| Tier | Engine | When to Use | Key Strengths |
| :--- | :--- | :--- | :--- |
| **Tier 1 (Preferred)** | **XeLaTeX (`ctexart`)** or **Typst** | Installed on machine (`xelatex` / `typst` found) | Native TeX math, `booktabs`, automatic numbering & cross-refs, crisp vector PDF inclusion (`\includegraphics{fig.pdf}`). Start from `templates/cumcm_main.tex`. |
| **Tier 2 (Zero-LaTeX Fallback)** | **HTML + KaTeX + `templates/paper_publication.css` → Headless Edge/Chrome PDF** | No TeX/Typst installed (common on Windows) | Zero install; delivers genuine three-line tables, real TeX-rendered math, vector SVG flowcharts, and exact `@page` A4 margins & centered pagination. |
| **Tier 3 (Word Deliverable)** | **DOCX (`python-docx` + OMML) or Pandoc from LaTeX** | Contest or user explicitly requires `.docx` | Native editable Word equations and official `.docx` template compatibility. |

## 2. Hard Typographic Rules (Applies to ALL Engines)

### 2.1 Page Geometry & CUMCM Standard (`format2026.doc`)
- **Paper & Margins**: A4 (`210 mm × 297 mm`), all four margins **≥ 2.5 cm** (recommend `26–27 mm` for comfortable visual breathing room).
- **Page 1 (Dedicated Abstract Page)**: Title + Abstract + Keywords on Page 1 alone; page break after; **no** commitment sheet (承诺书), **no** numbering page (编号专用页), **no** Table of Contents (目录).
- **Pagination**: Arabic numerals centered in the footer, starting at `1` on the Abstract page and running continuously through the final page.
- **Page Budget & Balance**:
  - **Main Body**: Target **22–28 pages** (strictly ≤ 30 pages for CUMCM). Avoid cramming a rich 4-problem paper into 14–16 cramped pages while dumping 100+ pages of raw code in the appendix.
  - **File Size**: Strictly ≤ 20 MB.
  - **Anonymity**: Zero team ID, author name, advisor, school, or division anywhere in text, figures, code defaults, or PDF metadata.

### 2.2 Authentic Three-Line Tables (`booktabs`) — ZERO Grid Boxes
- **NEVER** use full-grid gray-header HTML/Excel boxes with vertical borders (`|`).
- Use classic academic **three-line tables**:
  - Top rule: `1.5 pt solid #111`;
  - Header mid-rule: `0.75 pt solid #111`;
  - Bottom rule: `1.5 pt solid #111`;
  - **Zero vertical rules**, subtle or white header background, generous cell padding (`4pt 7pt`).
- **Prevent Vertical Character Stacking**: Set explicit `min-width` and `white-space: nowrap` on short label/status/mode columns (e.g., `策略模式`, `状态`) so a 4-character Chinese phrase NEVER wraps into 4 vertical lines (`保/底/最/优`).
- **Prevent Awkward Table Splits**: Keep compact tables intact (`break-inside: avoid`); for long tables (>15 rows), ensure `thead { display: table-header-group; }` and add a continuation note if split.
- **Caption Placement**: Table captions go **ABOVE** the table; figure captions go **BELOW** the figure.

### 2.3 Math Rendering (No Ugly Unicode Hacks)
- In **LaTeX/Typst**: Use native `$...$` and `\begin{equation}...\end{equation}` with `\label` / `\eqref`.
- In **Tier 2 HTML→Edge PDF**:
  - **Do NOT** fake equations with plain HTML `<i>`, `<sup>`, or mismatched Unicode glyphs (`𝒫`, `√`, `≤` mixing SimSun and Cambria inconsistently).
  - Render all inline and display math with **KaTeX** (embedded local/CDN stylesheet + auto-render before headless print, or pre-rendered KaTeX HTML/MathML) with right-aligned equation numbers `(1)`, `(2)`, ...
  - Keep font pairing clean: Chinese body in `SimSun` (`宋体`, 10.5 pt / 五号, line-height `1.55`), headings in `SimHei` (`黑体`), English & numerals in `Times New Roman` / `STIX Two`.

### 2.4 Mandatory Structural Diagrams (Vector SVG / TikZ)
Every full modeling paper MUST include at least:
1. **Figure 1: Overall Technical Roadmap (总体技术路线图)** placed right in Section 1/2 (Problem Analysis), linking Sub-problems 1→2→3→4 with short mechanism arrows (mirroring exemplary paper `B091` Fig. 1).
2. **Algorithm Flowcharts (核心算法流程图)** for major multi-step iterative or online scheduling models (clear Start → Decision Diamond → Branch → Feedback Loop → Stop).
- Render structural diagrams as crisp **inline SVG** (in HTML/Typst) or **TikZ / vector PDF** (in LaTeX) with unified muted academic palette (soft blue-gray fills `#eef4fa`, slate borders `#3b5b7c`, SimHei/SimSun labels, zero overlapping arrows).

### 2.5 Clean Citations & AI Disclosure
- Every reference in `参考文献` must have at least one inline citation `[1]`–`[k]` in the body text; prioritize primary original papers/monographs over generic textbooks; check for mixed-language typos (never write `Springer出版社`).
- When contest rules require or permit AI disclosure (e.g., 2026 CUMCM), include a concise **AI 工具使用声明** right before References stating tool scope honestly.
