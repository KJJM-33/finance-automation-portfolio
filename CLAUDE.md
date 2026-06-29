# CLAUDE.md

## Project Overview
finance-automation-portfolio automates financial portfolio analysis and generates PDF reports with summaries and case studies. It's designed to streamline portfolio tracking and reporting workflows.

## How to Run
1. Set up environment: `cp .env.example .env` and configure variables
2. Install dependencies: `pip install -r requirements.txt`
3. Generate reports: `python generate_portfolio_pdf.py`
4. Review output in portfolio_summary.md and generated PDFs

## Key Files
- `generate_portfolio_pdf.py`: Main script for PDF generation
- `portfolio_summary.md`: Output summary document
- `case_studies/`: Contains portfolio case studies
- `GOALS.md`: Project objectives
- `BUILD_REPORT.md`: Build/implementation details

## Do Not
- Commit `.env` file with real credentials
- Modify case_studies without updating GOALS.md
- Run PDF generation without validating requirements.txt is installed
- Use hardcoded paths; rely on environment variables from .env