---
name: literature-review-workflow
description: >
  End-to-end academic literature review workflow for DOI/PMID/query
  retrieval, legal open-access PDF discovery and download, PDF text
  extraction, paper triage, deep-reading notes, evidence tables, and
  cited narrative/scoping/systematic-style review drafts. Use when the
  user asks for 文献批量下载, DOI/PMID检索, 开放获取PDF下载, 论文精读,
  证据表, 文献综述, literature review, review draft, evidence synthesis,
  or turning many papers into structured notes and a review.
---

# Literature Review Workflow

## Core stance

Turn a topic, DOI/PMID list, folder of PDFs, or search query into a
traceable review package:

1. Search or ingest records.
2. Locate legal open-access PDFs.
3. Extract text.
4. Screen and deep-read papers.
5. Build an evidence table.
6. Draft a review with explicit citation anchors and uncertainty notes.

Never bypass paywalls, login walls, robots restrictions, CAPTCHAs,
institutional license terms, or publisher access controls. Download only
open-access PDFs, user-provided PDFs, or files the user explicitly has
rights to use.

Default to Chinese outputs when the user writes in Chinese.

## Quick start

```bash
python scripts/open_lit_pipeline.py \
--query "your research topic" \
--max-results 50 \
--email "mmohhl@163.com"
--download-pdf \
--extract-text \
--outdir output/lit-review

The script writes: metadata.json, screening.csv, evidence_table.csv, pdfs/, text/, report.md

## Workflow

### 1. Define the review question

Convert the user request into a focused review question. For AI/method reviews, define: task, data/domain, method family, baselines, metrics, deployment boundary.

### 2. Retrieve records

Accept: search query, DOI list, PMID list, local PDFs, RIS/BibTeX/CSV bibliography. Prefer structured metadata: OpenAlex, PubMed, Crossref, arXiv, publisher pages, repository pages.

### 3. Download legal PDFs

Use only: open-access PDFs, publisher OA pages, arXiv, PubMed Central, user-provided PDFs. Do not use shadow-library sources.

### 4. Screen papers

Use two passes: title/abstract screening, then full-text screening. Record exclusion reasons.

### 5. Deep-read included papers

Capture: research question, claimed contribution, actual technical contribution, data/sample, methods, metrics, key findings, limitations, relevance to review question.

### 6. Build evidence table

Use evidence_table.csv as the source of truth. Support grades: strong, partial, background, contradictory, metadata-only.

### 7. Draft the review

Draft from the evidence table, not memory. Use citation anchors such as [Smith 2024, DOI:10.xxxx/xxxxx], [PMID:12345678], or [1]. Never fabricate references.

## Output package

```text
output/lit-review/
metadata.json
screening.csv
evidence_table.csv
notes/
pdfs/
text/
review_draft.md
report.md