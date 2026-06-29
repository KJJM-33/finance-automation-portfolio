from fpdf import FPDF
from pathlib import Path
import re
import os

BASE_DIR = Path(__file__).parent


def md_to_lines(filepath: Path) -> list[tuple[str, str]]:
    """
    Read a Markdown file and return a list of (line_type, text) tuples.
    
    Line types:
      - 'h1'     : lines starting with '# '
      - 'h2'     : lines starting with '## '
      - 'h3'     : lines starting with '### '
      - 'bullet' : lines starting with '- ' or '* '
      - 'hr'     : horizontal rules (---, ***)
      - 'blank'  : empty lines
      - 'body'   : all other non-empty lines
    """
    lines: list[tuple[str, str]] = []

    if not filepath.exists():
        return [("body", f"[File not found: {filepath}]")]

    with open(filepath, "r", encoding="utf-8") as f:
        raw_lines = f.readlines()

    for raw in raw_lines:
        line = raw.rstrip("\n")

        if re.match(r"^#{3}\s+", line):
            text = re.sub(r"^#{3}\s+", "", line).strip()
            lines.append(("h3", text))
        elif re.match(r"^#{2}\s+", line):
            text = re.sub(r"^#{2}\s+", "", line).strip()
            lines.append(("h2", text))
        elif re.match(r"^#\s+", line):
            text = re.sub(r"^#\s+", "", line).strip()
            lines.append(("h1", text))
        elif re.match(r"^[-*]\s+", line):
            text = re.sub(r"^[-*]\s+", "", line).strip()
            # Strip inline markdown bold/italic
            text = re.sub(r"\*{1,2}([^*]+)\*{1,2}", r"\1", text)
            text = re.sub(r"`([^`]+)`", r"\1", text)
            lines.append(("bullet", text))
        elif re.match(r"^[-*]{3,}\s*$", line):
            lines.append(("hr", ""))
        elif line.strip() == "":
            lines.append(("blank", ""))
        else:
            # Strip inline markdown bold/italic/code
            text = line.strip()
            text = re.sub(r"\*{2}([^*]+)\*{2}", r"\1", text)
            text = re.sub(r"\*([^*]+)\*", r"\1", text)
            text = re.sub(r"`([^`]+)`", r"\1", text)
            # Strip leading > for blockquotes
            text = re.sub(r"^>\s*", "", text)
            lines.append(("body", text))

    return lines


class PortfolioPDF(FPDF):
    """Custom FPDF subclass with page number footer."""

    def footer(self) -> None:
        """Render page number at the bottom of each page."""
        self.set_y(-15)
        self.set_font("Helvetica", style="I", size=8)
        self.set_text_color(128, 128, 128)
        self.cell(0, 10, f"Page {self.page_no()}", align="C")


def build_pdf(output_path: Path) -> None:
    """
    Build the portfolio PDF from all source Markdown files.

    Reads portfolio_summary.md and the three case_study.md files in order,
    then writes a formatted PDF to output_path.
    """
    source_files: list[tuple[str, Path]] = [
        (
            "Portfolio Summary",
            BASE_DIR / "portfolio_summary.md",
        ),
        (
            "Case Study 1: Month-End Reconciliation Automation",
            BASE_DIR / "case_studies" / "01_month_end_reconciliation" / "case_study.md",
        ),
        (
            "Case Study 2: Budget Variance Report Automation",
            BASE_DIR / "case_studies" / "02_variance_report_generator" / "case_study.md",
        ),
        (
            "Case Study 3: Invoice Matching Automation",
            BASE_DIR / "case_studies" / "03_invoice_matching" / "case_study.md",
        ),
    ]

    pdf = PortfolioPDF(orientation="P", unit="mm", format="A4")
    pdf.set_auto_page_break(auto=True, margin=20)
    pdf.set_margins(left=20, top=20, right=20)

    # Colour palette
    COLOR_H1 = (15, 52, 96)       # deep navy
    COLOR_H2 = (31, 97, 141)      # medium blue
    COLOR_H3 = (52, 120, 160)     # lighter blue
    COLOR_BULLET_DOT = (41, 182, 246)  # accent teal
    COLOR_HR = (180, 180, 180)
    COLOR_BODY = (30, 30, 30)

    PAGE_WIDTH = 210
    LEFT_MARGIN = 20
    RIGHT_MARGIN = 20
    CONTENT_WIDTH = PAGE_WIDTH - LEFT_MARGIN - RIGHT_MARGIN  # 170 mm

    def safe_text(text: str) -> str:
        """Replace/strip characters outside latin-1 so Helvetica can render them."""
        replacements = {
            "\u2019": "'", "\u2018": "'",
            "\u201c": '"', "\u201d": '"',
            "\u2013": "-", "\u2014": "--", "\u2212": "-",
            "\u2022": "*", "\u00a3": "GBP", "\u20ac": "EUR",
            "\u2026": "...", "\u2192": "->", "\u2190": "<-",
            "\u00b1": "+/-", "\u00d7": "x", "\u00f7": "/",
            "\u2265": ">=", "\u2264": "<=", "\u2260": "!=",
            "\u00b0": "deg", "\u00b2": "2", "\u00b3": "3",
        }
        for orig, repl in replacements.items():
            text = text.replace(orig, repl)
        return text.encode("latin-1", errors="replace").decode("latin-1")

    for section_title, filepath in source_files:
        pdf.add_page()

        # Section divider banner
        pdf.set_fill_color(*COLOR_H1)
        pdf.rect(LEFT_MARGIN, 15, CONTENT_WIDTH, 12, style="F")
        pdf.set_xy(LEFT_MARGIN, 15)
        pdf.set_font("Helvetica", style="B", size=11)
        pdf.set_text_color(255, 255, 255)
        pdf.cell(CONTENT_WIDTH, 12, safe_text(section_title), align="C")
        pdf.ln(16)

        lines = md_to_lines(filepath)

        for line_type, text in lines:
            text = safe_text(text)

            if line_type == "blank":
                pdf.ln(3)

            elif line_type == "hr":
                pdf.set_draw_color(*COLOR_HR)
                y = pdf.get_y()
                pdf.line(LEFT_MARGIN, y, LEFT_MARGIN + CONTENT_WIDTH, y)
                pdf.ln(4)

            elif line_type == "h1":
                pdf.ln(4)
                pdf.set_font("Helvetica", style="B", size=16)
                pdf.set_text_color(*COLOR_H1)
                pdf.set_x(LEFT_MARGIN)
                pdf.multi_cell(CONTENT_WIDTH, 8, text, align="L")
                # Underline effect
                y = pdf.get_y()
                pdf.set_draw_color(*COLOR_H1)
                pdf.set_line_width(0.5)
                pdf.line(LEFT_MARGIN, y, LEFT_MARGIN + CONTENT_WIDTH, y)
                pdf.set_line_width(0.2)
                pdf.ln(4)

            elif line_type == "h2":
                pdf.ln(3)
                pdf.set_font("Helvetica", style="B", size=13)
                pdf.set_text_color(*COLOR_H2)
                pdf.set_x(LEFT_MARGIN)
                pdf.multi_cell(CONTENT_WIDTH, 7, text, align="L")
                pdf.ln(2)

            elif line_type == "h3":
                pdf.ln(2)
                pdf.set_font("Helvetica", style="B", size=11)
                pdf.set_text_color(*COLOR_H3)
                pdf.set_x(LEFT_MARGIN)
                pdf.multi_cell(CONTENT_WIDTH, 6, text, align="L")
                pdf.ln(1)

            elif line_type == "bullet":
                pdf.set_font("Helvetica", style="", size=10)
                pdf.set_text_color(*COLOR_BODY)
                indent = 8
                bullet_col_width = 5
                text_width = CONTENT_WIDTH - indent - bullet_col_width

                x_start = LEFT_MARGIN + indent
                y_before = pdf.get_y()

                # Draw bullet dot
                pdf.set_fill_color(*COLOR_BULLET_DOT)
                pdf.ellipse(
                    x_start,
                    y_before + 2.5,
                    1.5,
                    1.5,
                    style="F",
                )

                pdf.set_xy(x_start + bullet_col_width, y_before)
                pdf.multi_cell(text_width, 5.5, text, align="L")
                pdf.ln(0.5)

            elif line_type == "body":
                pdf.set_font("Helvetica", style="", size=10)
                pdf.set_text_color(*COLOR_BODY)
                pdf.set_x(LEFT_MARGIN)
                if text.strip():
                    pdf.multi_cell(CONTENT_WIDTH, 5.5, text, align="L")
                pdf.ln(0.5)

    # Cover page inserted at position 1
    pdf.page = 0
    pdf.pages[0] = b""  # clear placeholder

    # Re-insert cover as page 1 by building a fresh PDF with cover first
    # Rebuild with cover page prepended
    final_pdf = PortfolioPDF(orientation="P", unit="mm", format="A4")
    final_pdf.set_auto_page_break(auto=True, margin=20)
    final_pdf.set_margins(left=20, top=20, right=20)

    # --- Cover Page ---
    final_pdf.add_page()
    final_pdf.set_fill_color(*COLOR_H1)
    final_pdf.rect(0, 0, 210, 297, style="F")

    final_pdf.set_y(80)
    final_pdf.set_font("Helvetica", style="B", size=28)
    final_pdf.set_text_color(255, 255, 255)
    final_pdf.cell(0, 14, "Finance Automation Portfolio", align="C")
    final_pdf.ln(16)

    final_pdf.set_font("Helvetica", style="", size=14)
    final_pdf.set_text_color(180, 210, 240)
    final_pdf.cell(0, 8, "Python Automation Win Examples", align="C")
    final_pdf.ln(10)
    final_pdf.cell(0, 8, "Keyaan Martin", align="C")
    final_pdf.ln(10)

    final_pdf.set_font("Helvetica", style="I", size=11)
    final_pdf.set_text_color(140, 180, 220)
    final_pdf.cell(
        0,
        7,
        "Cost Savings | Hours Reclaimed | Error Rate Reduction",
        align="C",
    )

    # Decorative horizontal bar
    final_pdf.set_y(160)
    final_pdf.set_fill_color(41, 182, 246)
    final_pdf.rect(40, 160, 130, 2, style="F")

    final_pdf.set_y(170)
    final_pdf.set_font("Helvetica", style="", size=10)
    final_pdf.set_text_color(140, 180, 220)
    final_pdf.cell(0, 6, "Demonstrating technical edge over pure finance candidates", align="C")
    final_pdf.ln(8)
    final_pdf.cell(0, 6, "Three numbers-backed case studies with runnable Python code", align="C")

    # --- Main content pages from first PDF ---
    for section_title, filepath in source_files:
        final_pdf.add_page()

        final_pdf.set_fill_color(*COLOR_H1)
        final_pdf.rect(LEFT_MARGIN, 15, CONTENT_WIDTH, 12, style="F")
        final_pdf.set_xy(LEFT_MARGIN, 15)
        final_pdf.set_font("Helvetica", style="B", size=11)
        final_pdf.set_text_color(255, 255, 255)
        final_pdf.cell(CONTENT_WIDTH, 12, safe_text(section_title), align="C")
        final_pdf.ln(16)

        lines = md_to_lines(filepath)

        for line_type, text in lines:
            text = safe_text(text)

            if line_type == "blank":
                final_pdf.ln(3)

            elif line_type == "hr":
                final_pdf.set_draw_color(*COLOR_HR)
                y = final_pdf.get_y()
                final_pdf.line(LEFT_MARGIN, y, LEFT_MARGIN + CONTENT_WIDTH, y)
                final_pdf.ln(4)

            elif line_type == "h1":
                final_pdf.ln(4)
                final_pdf.set_font("Helvetica", style="B", size=16)
                final_pdf.set_text_color(*COLOR_H1)
                final_pdf.set_x(LEFT_MARGIN)
                final_pdf.multi_cell(CONTENT_WIDTH, 8, text, align="L")
                y = final_pdf.get_y()
                final_pdf.set_draw_color(*COLOR_H1)
                final_pdf.set_line_width(0.5)
                final_pdf.line(LEFT_MARGIN, y, LEFT_MARGIN + CONTENT_WIDTH, y)
                final_pdf.set_line_width(0.2)
                final_pdf.ln(4)

            elif line_type == "h2":
                final_pdf.ln(3)
                final_pdf.set_font("Helvetica", style="B", size=13)
                final_pdf.set_text_color(*COLOR_H2)
                final_pdf.set_x(LEFT_MARGIN)
                final_pdf.multi_cell(CONTENT_WIDTH, 7, text, align="L")
                final_pdf.ln(2)

            elif line_type == "h3":
                final_pdf.ln(2)
                final_pdf.set_font("Helvetica", style="B", size=11)
                final_pdf.set_text_color(*COLOR_H3)
                final_pdf.set_x(LEFT_MARGIN)
                final_pdf.multi_cell(CONTENT_WIDTH, 6, text, align="L")
                final_pdf.ln(1)

            elif line_type == "bullet":
                final_pdf.set_font("Helvetica", style="", size=10)
                final_pdf.set_text_color(*COLOR_BODY)
                indent = 8
                bullet_col_width = 5
                text_width = CONTENT_WIDTH - indent - bullet_col_width
                x_start = LEFT_MARGIN + indent
                y_before = final_pdf.get_y()

                final_pdf.set_fill_color(*COLOR_BULLET_DOT)
                final_pdf.ellipse(
                    x_start,
                    y_before + 2.5,
                    1.5,
                    1.5,
                    style="F",
                )

                final_pdf.set_xy(x_start + bullet_col_width, y_before)
                final_pdf.multi_cell(text_width, 5.5, text, align="L")
                final_pdf.ln(0.5)

            elif line_type == "body":
                final_pdf.set_font("Helvetica", style="", size=10)
                final_pdf.set_text_color(*COLOR_BODY)
                final_pdf.set_x(LEFT_MARGIN)
                if text.strip():
                    final_pdf.multi_cell(CONTENT_WIDTH, 5.5, text, align="L")
                final_pdf.ln(0.5)

    final_pdf.output(str(output_path))
    print(f"Portfolio PDF saved to: {output_path}")


if __name__ == "__main__":
    output_path = BASE_DIR / "portfolio.pdf"
    build_pdf(output_path)
    print("Done.")
