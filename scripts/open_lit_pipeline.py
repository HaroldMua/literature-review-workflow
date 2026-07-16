#!/usr/bin/env python3
"""
Open literature retrieval helper.

Functions:
1. Search OpenAlex by query.
2. Resolve DOI / PMID metadata.
3. Find legal open-access PDF URLs.
4. Download OA PDFs.
5. Extract PDF text if parser exists.
6. Generate screening and evidence tables.
"""

import argparse
import csv
import json
import re
import time
import urllib.parse
import urllib.request
from pathlib import Path

USER_AGENT = "literature-review-workflow/1.0"

EVIDENCE_COLUMNS = [
    "record_id",
    "cite_key",
    "title",
    "year",
    "journal",
    "doi",
    "pmid",
    "status_keep_exclude",
    "screening_reason",
    "study_type",
    "population_dataset",
    "method_intervention",
    "comparator",
    "outcome_metric",
    "key_findings",
    "limitations",
    "relevance_to_review",
    "evidence_strength",
    "notes",
    "pdf_path",
    "text_path",
]


def request_json(url, params=None):
    if params:
        url = f"{url}?{urllib.parse.urlencode(params)}"
    req = urllib.request.Request(
        url, headers={"User-Agent": USER_AGENT, "Accept": "application/json"}
    )
    with urllib.request.urlopen(req, timeout=30) as response:
        return json.loads(response.read().decode("utf-8"))


def search_openalex(query, max_results=50, email=None):
    """Search OpenAlex API for relevant literature."""
    print(f"Searching OpenAlex for: '{query}'...")
    url = "https://api.openalex.org/works"
    params = {
        "search": query,
        "per_page": min(max_results, 100),
    }
    if email:
        params["mailto"] = email

    try:
        data = request_json(url, params)
        results = data.get("results", [])
        records = []
        for idx, item in enumerate(results[:max_results]):
            # Extract basic metadata
            doi = item.get("doi", "")
            if doi:
                doi = doi.replace("https://doi.org/", "")

            pmid = ""
            ids = item.get("ids", {})
            if "pmid" in ids:
                pmid = ids["pmid"].replace("https://pubmed.ncbi.nlm.nih.gov/", "")

            # Look for open access PDF URL
            oa_info = item.get("open_access", {})
            pdf_url = oa_info.get("oa_url", "") or item.get("primary_location", {}).get("pdf_url", "")

            # Backup host check
            if not pdf_url and oa_info.get("is_oa"):
                for loc in item.get("locations", []):
                    if loc.get("pdf_url"):
                        pdf_url = loc["pdf_url"]
                        break

            record = {
                "record_id": f"rec_{idx + 1:03d}",
                "title": item.get("title", "Untitled"),
                "year": item.get("publication_year", ""),
                "journal": item.get("primary_location", {}).get("source", {}).get("display_name", ""),
                "doi": doi,
                "pmid": pmid,
                "pdf_url": pdf_url if pdf_url else "",
                "pdf_path": "",
                "text_path": ""
            }
            records.append(record)
        return records
    except Exception as e:
        print(f"Error searching OpenAlex: {e}")
        return []


def download_pdf(url, output_path):
    """Safely download a PDF from a legal OA URL."""
    try:
        req = urllib.request.Request(url, headers={"User-Agent": USER_AGENT})
        with urllib.request.urlopen(req, timeout=30) as response:
            output_path.write_bytes(response.read())
        return True
    except Exception as e:
        print(f"Failed to download {url}: {e}")
        return False


def write_csv(filepath, rows, columns):
    """Helper to write structured data tables."""
    with open(filepath, "w", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, fieldnames=columns)
        writer.writeheader()
        writer.writerows(rows)


def main():
    parser = argparse.ArgumentParser(description="Academic literature review retrieval pipeline.")
    parser.add_argument("--query", type=str, required=True, help="Search query string")
    parser.add_argument("--max-results", type=int, default=50, help="Max results to return")
    parser.add_argument("--email", type=str, default=None, help="Email for OpenAlex polite pool")
    parser.add_argument("--download-pdf", action="store_true", help="Download open-access PDFs")
    parser.add_argument("--extract-text", action="store_true", help="Placeholder for text extraction flag")
    parser.add_argument("--outdir", type=str, default="output/lit-review", help="Output directory")

    args = parser.parse_args()
    outdir = Path(args.outdir)
    outdir.mkdir(parents=True, exist_ok=True)

    # Run Search
    records = search_openalex(args.query, args.max_results, args.email)
    if not records:
        print("No records found.")
        return

    # Download PDFs if requested
    if args.download_pdf:
        pdf_dir = outdir / "pdfs"
        pdf_dir.mkdir(exist_ok=True)
        print(f"Downloading PDFs to {pdf_dir}...")
        for r in records:
            if r["pdf_url"]:
                safe_title = re.sub(r'[\\/*?:"<>|]', "", r["title"])[:50].strip().replace(" ", "_")
                pdf_filename = f"{r['record_id']}_{safe_title}.pdf"
                pdf_path = pdf_dir / pdf_filename
                if download_pdf(r["pdf_url"], pdf_path):
                    r["pdf_path"] = str(pdf_path.relative_to(outdir))
                    time.sleep(1)  # Polite delay

    # Save Metadata JSON
    with open(outdir / "metadata.json", "w", encoding="utf-8") as f:
        json.dump(records, f, indent=2, ensure_ascii=False)

    # Generate screening.csv
    screening_columns = ["record_id", "title", "year", "journal", "doi", "pmid", "screening_decision",
                         "screening_reason"]
    screening_rows = []
    for r in records:
        row = {k: r.get(k, "") for k in screening_columns}
        row["screening_decision"] = ""
        row["screening_reason"] = ""
        screening_rows.append(row)
    write_csv(outdir / "screening.csv", screening_rows, screening_columns)

    # Generate evidence_table.csv
    evidence_rows = []
    for r in records:
        evidence_rows.append({
            "record_id": r["record_id"],
            "cite_key": "",
            "title": r["title"],
            "year": r["year"],
            "journal": r["journal"],
            "doi": r["doi"],
            "pmid": r["pmid"],
            "pdf_path": r["pdf_path"],
            "text_path": r["text_path"],
        })
    write_csv(outdir / "evidence_table.csv", evidence_rows, EVIDENCE_COLUMNS)

    # Generate Retrieval Report
    report = f"""# Literature Review Retrieval Report

Records: {len(records)}

Files:
- metadata.json
- screening.csv
- evidence_table.csv
- pdfs/

Next steps:
1. Screen papers.
2. Fill evidence table.
3. Draft review from evidence table.
"""
    (outdir / "report.md").write_text(report, encoding="utf-8")
    print(f"Pipeline processing complete. All output saved to: {outdir}")


if __name__ == "__main__":
    main()