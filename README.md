# PDF Table Extraction Benchmark: Plain Text (`pypdf`) vs 3-Tier Structured Extraction (Grid + LaTeX `booktabs` + Selective OCR)

Reproducible benchmark comparing standard flat PDF text extraction against structured Markdown + JSON table extraction (including horizontal-rule-only financial/academic `booktabs` tables and scanned image PDFs) for **RAG, n8n, Make, and AI Agent pipelines**.

## Measured Results (Python 3.12 · CPU-only · 100% MIT / Apache-2.0)

| Document | Plain `pypdf` (chars / tables / ms) | Structured Pipeline (chars / MD+JSON tables / OCR / chunks / ms) |
|---|---|---|
| Ruled multi-column invoice (1p) | 230 chars / **0 tables** / 3.9 ms | 311 chars / **1 table** / OCR:0 / 1 chunk / 7.5 ms |
| Quarterly P&L table (1p) | 267 chars / **0 tables** / 3.0 ms | 348 chars / **1 table** / OCR:0 / 1 chunk / 8.1 ms |
| 10-page report with 4 tables | 1,215 chars / **0 tables** / 9.9 ms | 1,488 chars / **4 tables** / OCR:0 / 2 chunks / 30.1 ms |
| Scanned image-only PDF (OCR) | 0 chars / **0 tables** / 1.8 ms | 65 chars / **0 tables** / OCR:1 / 1 chunk / 2,270.1 ms |
| **arXiv `1706.03762` p.6,8,9 (LaTeX booktabs)** | 9,645 chars / **0 tables** / 85.8 ms | 10,765 chars / **3 tables** / OCR:0 / 14 chunks / 244.5 ms |

## Real-World Before vs After (`arXiv 1706.03762`, Page 6 Table 1)

### Plain text extraction (flattened unreadable stream)
```text
Table 1: Maximum path lengths, per-layer complexity and minimum number of sequential operations for different layer types. Layer Type Complexity per Layer Sequential Operations Maximum Path Length Self-Attention O(n2·d) O(1) O(1) Recurrent O(n·d2) O(n) O(n) ...
```

### 3-Tier Structured Extraction (Markdown + JSON `headers`/`rows`)
```markdown
| LayerType | ComplexityperLayer | Sequential | MaximumPathLength |
| --- | --- | --- | --- |
|  |  | Operations |  |
| Self-Attention | O(n2·d) | O(1) | O(1) |
| Recurrent | O(n·d2) | O(n) | O(n) |
| Convolutional | O(k·n·d2) | O(1) | O(log (n)) k |
| Self-Attention(restricted) | O(r·n·d) | O(1) | O(n/r) |
```

## Run Locally

```bash
pip install httpx pypdf pdfplumber
python benchmark.py
```

## Hosted Serverless API, MCP & n8n Workflow (Zero Local Python / ONNX Setup)

- **Apify Store (Batch + Standby HTTP API + MCP)**: https://apify.com/structdatahq/pdf-table-extractor
- **Ready-to-import n8n Workflow**: [`n8n-workflow-pdf-table-extractor.json`](./n8n-workflow-pdf-table-extractor.json) (extracts PDF/DOCX/XLSX/PPTX/HTML/CSV/EPUB into structured `tables[]` and table-preserving RAG `chunks[]`).
