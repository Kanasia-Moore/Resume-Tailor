from __future__ import annotations

import argparse
from pathlib import Path

from render_pdf import DEFAULT_MASTER, OUTPUT_DIR, read_json, render_pdf
from resume_layout import DEFAULT_SELECTION, render_preview

DEFAULT_HTML = OUTPUT_DIR / "resume_preview.html"
DEFAULT_PDF = OUTPUT_DIR / "resume_preview.pdf"


def main() -> None:
    parser = argparse.ArgumentParser(description="Render the standard resume preview from verified master data.")
    parser.add_argument("--master", type=Path, default=DEFAULT_MASTER)
    parser.add_argument("--selection", type=Path, default=DEFAULT_SELECTION)
    parser.add_argument("--html", type=Path, default=DEFAULT_HTML)
    parser.add_argument("--pdf", type=Path, default=DEFAULT_PDF)
    parser.add_argument("--preview-only", action="store_true")
    strength_options = parser.add_mutually_exclusive_group()
    strength_options.add_argument("--strength", action="append", metavar="ID",
                                  help="Select at least three strengths in the order specified.")
    strength_options.add_argument("--job-description", type=Path,
                                  help="Rank strengths using the requirements in a job description file.")
    args = parser.parse_args()

    try:
        job_description = args.job_description.read_text(encoding="utf-8-sig") if args.job_description else ""
        html = render_preview(read_json(args.master), read_json(args.selection),
                           strength_ids=args.strength, job_description=job_description)
    except (IndexError, KeyError, OSError, ValueError) as exc:
        parser.error(f"Check the preview selection against the master resume ({exc}).")

    args.html.parent.mkdir(parents=True, exist_ok=True)
    args.html.write_text(html, encoding="utf-8")
    print(f"Wrote {args.html}")
    if not args.preview_only:
        print(f"Wrote {render_pdf(args.html, args.pdf)}")


if __name__ == "__main__":
    main()
