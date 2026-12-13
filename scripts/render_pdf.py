from __future__ import annotations

from pathlib import Path

from resume_layout import ATS_CSS, ATS_TEMPLATE, DEFAULT_CSS, DEFAULT_TEMPLATE, render_tailored
from validate_resume import (
    DEFAULT_HTML, DEFAULT_MASTER, DEFAULT_PDF, DEFAULT_REPORT, DEFAULT_TAILORED,
    OUTPUT_DIR, read_json, validate, write_hyperlink_report,
)


def render_html(data: dict, template_path: Path, css_path: Path, *, master: dict | None = None) -> str:
    return render_tailored(data, master if master is not None else read_json(DEFAULT_MASTER), template_path, css_path)


def write_html(tailored_path: Path, template_path: Path, css_path: Path, output_html: Path,
               *, master_path: Path = DEFAULT_MASTER) -> Path:
    html_text = render_html(read_json(tailored_path), template_path, css_path, master=read_json(master_path))
    output_html.parent.mkdir(parents=True, exist_ok=True)
    output_html.write_text(html_text, encoding="utf-8")
    return output_html


def render_pdf(output_html: Path, output_pdf: Path) -> Path:
    """Use Playwright so browser anchors remain clickable in the PDF."""
    from playwright.sync_api import sync_playwright

    output_pdf.parent.mkdir(parents=True, exist_ok=True)
    with sync_playwright() as playwright:
        edge = Path("C:/Program Files (x86)/Microsoft/Edge/Application/msedge.exe")
        browser = playwright.chromium.launch(channel="msedge") if not Path(playwright.chromium.executable_path).exists() and edge.exists() else playwright.chromium.launch()
        page = browser.new_page()
        page.goto(output_html.resolve().as_uri(), wait_until="networkidle")
        page.pdf(
            path=str(output_pdf),
            format="Letter",
            print_background=True,
            prefer_css_page_size=True,
            margin={"top": "0", "right": "0", "bottom": "0", "left": "0"},
        )
        browser.close()
    return output_pdf


def main() -> None:
    import argparse

    parser = argparse.ArgumentParser(description="Render tailored resume JSON to HTML and PDF.")
    parser.add_argument("--master", type=Path, default=DEFAULT_MASTER)
    parser.add_argument("--tailored", type=Path, default=DEFAULT_TAILORED)
    parser.add_argument("--layout", choices=("standard", "ats"), default="standard")
    parser.add_argument("--template", type=Path)
    parser.add_argument("--css", type=Path)
    parser.add_argument("--html", type=Path, default=DEFAULT_HTML)
    parser.add_argument("--pdf", type=Path, default=DEFAULT_PDF)
    parser.add_argument("--report", type=Path, default=DEFAULT_REPORT)
    args = parser.parse_args()

    write_hyperlink_report(args.master, args.tailored, args.report)
    preflight_errors = validate(args.master, args.tailored)
    if preflight_errors:
        for error in preflight_errors:
            print(f"ERROR: {error}")
        raise SystemExit(1)

    template = args.template or (ATS_TEMPLATE if args.layout == "ats" else DEFAULT_TEMPLATE)
    css = args.css or (ATS_CSS if template.resolve() == ATS_TEMPLATE else DEFAULT_CSS)
    html_path = write_html(args.tailored, template, css, args.html, master_path=args.master)
    write_hyperlink_report(args.master, args.tailored, args.report, html_path)

    html_errors = validate(args.master, args.tailored, html_path)
    if html_errors:
        for error in html_errors:
            print(f"ERROR: {error}")
        raise SystemExit(1)

    pdf_path = render_pdf(html_path, args.pdf)

    final_errors = validate(args.master, args.tailored, html_path, pdf_path)
    if final_errors:
        for error in final_errors:
            print(f"ERROR: {error}")
        raise SystemExit(1)

    print(f"Wrote {html_path}")
    print(f"Wrote {pdf_path}")
    print(f"Wrote {args.report}")


if __name__ == "__main__":
    main()
