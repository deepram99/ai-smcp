from __future__ import annotations

import hashlib
import csv
import json
import time
import shutil
import xml.etree.ElementTree as ET
import zipfile
from html.parser import HTMLParser
from pathlib import Path
from typing import Any

from .paths import DIRS
from .retrieval_core import build_indexes
from .storage import read_json, read_rows, write_json, write_rows

SUPPORTED_TEXT_TYPES = {"txt", "csv", "json", "docx", "xlsx", "pdf", "pptx", "html"}
PARSER_VERSION = "v1-real-txt-csv-json-docx-xlsx-pdf-pptx-html"
CHUNKER_VERSION = "v1-simple-paragraph"


def submit_ingestion_batch(batch_path: str, rebuild_indexes: bool = True, data_mode: str = "smoke") -> dict[str, Any]:
    """Validate a batch manifest and record recoverable parser status."""
    start = time.perf_counter()
    batch = Path(batch_path)
    manifest_path = batch / "manifest.jsonl"
    if not manifest_path.exists():
        report = {"batch_path": batch_path, "status": "failed", "errors": [f"Missing manifest: {manifest_path}"], "skipped_unchanged_file_count": 0}
        write_json(DIRS["logs"] / "ingestion" / "last_ingestion_report.json", report)
        return report
    state_path = DIRS["processed"] / "ingestion_state.json"
    state = read_json(state_path, {})
    errors, processed, skipped, unsupported = [], [], 0, []
    new_raw_files: list[dict[str, Any]] = []
    new_documents: list[dict[str, Any]] = []
    new_elements: list[dict[str, Any]] = []
    new_chunks: list[dict[str, Any]] = []
    new_row_narratives: list[dict[str, Any]] = []
    for line_no, line in enumerate(manifest_path.read_text(encoding="utf-8").splitlines(), start=1):
        if not line.strip():
            continue
        try:
            item = json.loads(line)
            rel = item["relative_path"]
            file_path = batch / "files" / rel
            if not file_path.exists():
                errors.append({"line": line_no, "error": f"File not found: {rel}"})
                continue
            digest = hashlib.sha256(file_path.read_bytes()).hexdigest()
            key = f"{batch.resolve()}::{rel}"
            if state.get(key, {}).get("sha256") == digest:
                skipped += 1
                continue
            parsed = parse_supported_file(file_path, item, batch.name, digest)
            if parsed["parser_status"] == "unsupported":
                unsupported.append({"line": line_no, "relative_path": rel, "error": parsed["error"]})
                state[key] = {"sha256": digest, "processed_at": time.time(), "metadata": item, "parser_status": "unsupported"}
                continue
            state[key] = {"sha256": digest, "processed_at": time.time(), "metadata": item, "parser_status": "processed"}
            new_raw_files.append(parsed["raw_file"])
            new_documents.append(parsed["document"])
            new_elements.extend(parsed["elements"])
            new_chunks.extend(parsed["chunks"])
            new_row_narratives.extend(parsed["row_narratives"])
            processed.append({"source_file_id": item.get("source_file_id", key), "relative_path": rel, "sha256": digest, "parser_status": "processed", "chunk_count": len(parsed["chunks"]), "element_count": len(parsed["elements"])})
        except Exception as exc:
            errors.append({"line": line_no, "error": str(exc)})
    write_json(state_path, state)
    if new_documents or new_chunks or new_row_narratives:
        append_processed_rows("raw_files", new_raw_files, replace_ids=[row["raw_file_id"] for row in new_raw_files], id_field="raw_file_id")
        append_processed_rows("documents", new_documents, replace_ids=[row["doc_id"] for row in new_documents], id_field="doc_id")
        append_processed_rows("document_elements", new_elements, replace_ids=[row["element_id"] for row in new_elements], id_field="element_id")
        append_processed_rows("doc_chunks", new_chunks, replace_ids=[row["chunk_id"] for row in new_chunks], id_field="chunk_id")
        append_processed_rows("row_narratives", new_row_narratives, replace_ids=[row["row_id"] for row in new_row_narratives], id_field="row_id")
    index_report = build_indexes(data_mode) if rebuild_indexes else {}
    report = {
        "batch_path": batch_path,
        "status": "completed_with_errors" if errors or unsupported else "completed",
        "processed_file_count": len(processed),
        "skipped_unchanged_file_count": skipped,
        "unsupported_file_count": len(unsupported),
        "failed_file_count": len(errors),
        "processed": processed,
        "errors": errors,
        "unsupported": unsupported,
        "new_rows": {"raw_files": len(new_raw_files), "documents": len(new_documents), "document_elements": len(new_elements), "doc_chunks": len(new_chunks), "row_narratives": len(new_row_narratives)},
        "index_report": index_report,
        "elapsed_ms": round((time.perf_counter() - start) * 1000, 2),
    }
    write_json(DIRS["logs"] / "ingestion" / "last_ingestion_report.json", report)
    return report


def append_processed_rows(table: str, new_rows: list[dict[str, Any]], replace_ids: list[str], id_field: str) -> None:
    """Append rows to a processed canonical table, replacing old versions by id."""
    path = DIRS["processed"] / f"{table}.parquet"
    existing = [row for row in read_rows(path) if row.get(id_field) not in set(replace_ids)]
    write_rows(path, existing + new_rows)


def parse_supported_file(file_path: Path, manifest: dict[str, Any], batch_id: str, digest: str) -> dict[str, Any]:
    """Parse supported artifacts into canonical document rows."""
    extension = file_path.suffix.lower().lstrip(".")
    raw_file_id = manifest.get("source_file_id") or f"{batch_id}:{manifest['relative_path']}"
    doc_id = f"DOC-{raw_file_id}"
    if extension not in SUPPORTED_TEXT_TYPES:
        return {"parser_status": "unsupported", "error": f"Unsupported file type for v1 parser: {extension or '(none)'}"}

    raw_file = {
        "raw_file_id": raw_file_id,
        "batch_id": batch_id,
        "tenant_id": "local",
        "source_system": manifest.get("source_system", ""),
        "source_uri": str(file_path),
        "relative_path": manifest.get("relative_path", ""),
        "file_name": file_path.name,
        "file_extension": extension,
        "mime_type": extension,
        "file_size_bytes": file_path.stat().st_size,
        "sha256_hash": digest,
        "modified_at": time.strftime("%Y-%m-%dT%H:%M:%S", time.localtime(file_path.stat().st_mtime)),
        "ingested_at": time.strftime("%Y-%m-%dT%H:%M:%S"),
        "parser_status": "processed",
        "parser_name": f"{extension}_parser",
        "parser_version": PARSER_VERSION,
        "active_flag": True,
    }
    document = {
        "doc_id": doc_id,
        "raw_file_id": raw_file_id,
        "project_id": manifest.get("project_id", ""),
        "program_id": manifest.get("program_id", ""),
        "artifact_type": manifest.get("artifact_type", extension),
        "title": manifest.get("title", file_path.stem),
        "author": manifest.get("created_by", ""),
        "created_at": manifest.get("created_at", ""),
        "reporting_week": manifest.get("reporting_week", ""),
        "source_system": manifest.get("source_system", ""),
        "confidentiality": manifest.get("confidentiality", "internal"),
        "access_scope": manifest.get("access_scope", "internal"),
        "authoritative_flag": manifest.get("authoritative_flag", False),
        "document_status": "active",
        "active_flag": True,
    }
    elements, row_narratives = extract_elements(file_path, extension, doc_id, manifest)
    chunks = chunk_elements(elements, document, manifest, raw_file_id)
    return {"parser_status": "processed", "raw_file": raw_file, "document": document, "elements": elements, "chunks": chunks, "row_narratives": row_narratives}


def extract_elements(file_path: Path, extension: str, doc_id: str, manifest: dict[str, Any]) -> tuple[list[dict[str, Any]], list[dict[str, Any]]]:
    """Extract canonical document elements and row narratives from supported file types."""
    if extension == "txt":
        text = file_path.read_text(encoding="utf-8", errors="replace")
        return [element_row(doc_id, 1, "text", text)], []
    if extension == "json":
        payload = json.loads(file_path.read_text(encoding="utf-8"))
        text = json.dumps(payload, indent=2, default=str)
        narratives = []
        if isinstance(payload, list):
            for ix, row in enumerate(payload, start=1):
                if isinstance(row, dict):
                    narratives.append(row_narrative(doc_id, ix, "json", row, manifest))
        elif isinstance(payload, dict):
            narratives.append(row_narrative(doc_id, 1, "json", payload, manifest))
        return [element_row(doc_id, 1, "json", text)], narratives
    if extension == "csv":
        return extract_csv_elements(file_path, doc_id, manifest)
    if extension == "docx":
        return extract_docx_elements(file_path, doc_id)
    if extension == "xlsx":
        return extract_xlsx_elements(file_path, doc_id, manifest)
    if extension == "pdf":
        return extract_pdf_elements(file_path, doc_id)
    if extension == "pptx":
        return extract_pptx_elements(file_path, doc_id)
    if extension == "html":
        return extract_html_elements(file_path, doc_id)
    return [], []


def extract_csv_elements(file_path: Path, doc_id: str, manifest: dict[str, Any]) -> tuple[list[dict[str, Any]], list[dict[str, Any]]]:
    with file_path.open("r", newline="", encoding="utf-8-sig", errors="replace") as handle:
        rows = list(csv.DictReader(handle))
    elements = []
    narratives = []
    for ix, row in enumerate(rows, start=1):
        text = " | ".join(f"{key}: {value}" for key, value in row.items())
        elements.append(element_row(doc_id, ix, "table_row", text, table_json=json.dumps(row, default=str), row_number=ix))
        narratives.append(row_narrative(doc_id, ix, "csv", row, manifest))
    if not elements:
        elements.append(element_row(doc_id, 1, "table", "CSV file contained headers but no data rows."))
    return elements, narratives


def extract_docx_elements(file_path: Path, doc_id: str) -> tuple[list[dict[str, Any]], list[dict[str, Any]]]:
    """Read paragraph text from a DOCX package using stdlib zip/xml parsing."""
    namespace = {"w": "http://schemas.openxmlformats.org/wordprocessingml/2006/main"}
    with zipfile.ZipFile(file_path) as archive:
        xml_text = archive.read("word/document.xml")
    root = ET.fromstring(xml_text)
    elements = []
    order = 1
    for paragraph in root.findall(".//w:p", namespace):
        runs = [node.text or "" for node in paragraph.findall(".//w:t", namespace)]
        text = "".join(runs).strip()
        if text:
            paragraph_style = paragraph.find(".//w:pPr/w:pStyle", namespace)
            style_name = (paragraph_style.attrib.get(f"{{{namespace['w']}}}val", "") if paragraph_style is not None else "").lower()
            has_numbering = paragraph.find(".//w:pPr/w:numPr", namespace) is not None
            if style_name.startswith("heading") or (order == 1 and len(text) <= 90):
                element_type = "heading"
            elif has_numbering or text.startswith(("-", "*", "\u2022")):
                element_type = "list_item"
            else:
                element_type = "paragraph"
            row = element_row(doc_id, order, element_type, text)
            row["section_title"] = element_type
            elements.append(row)
            order += 1
    if not elements:
        elements.append(element_row(doc_id, 1, "paragraph", "DOCX file parsed but no paragraph text was found."))
    return elements, []


def extract_xlsx_elements(file_path: Path, doc_id: str, manifest: dict[str, Any]) -> tuple[list[dict[str, Any]], list[dict[str, Any]]]:
    """Read worksheet rows from XLSX OOXML using stdlib zip/xml parsing."""
    ns = {
        "main": "http://schemas.openxmlformats.org/spreadsheetml/2006/main",
        "rel": "http://schemas.openxmlformats.org/package/2006/relationships",
    }
    elements: list[dict[str, Any]] = []
    narratives: list[dict[str, Any]] = []
    with zipfile.ZipFile(file_path) as archive:
        shared_strings = load_xlsx_shared_strings(archive)
        workbook = ET.fromstring(archive.read("xl/workbook.xml"))
        workbook_rels = ET.fromstring(archive.read("xl/_rels/workbook.xml.rels"))
        rel_map = {
            rel.attrib["Id"]: rel.attrib["Target"]
            for rel in workbook_rels.findall(".//{http://schemas.openxmlformats.org/package/2006/relationships}Relationship")
        }
        order = 1
        for sheet in workbook.findall(".//main:sheets/main:sheet", ns):
            sheet_name = sheet.attrib.get("name", "Sheet")
            rel_id = sheet.attrib.get("{http://schemas.openxmlformats.org/officeDocument/2006/relationships}id", "")
            target = rel_map.get(rel_id, "")
            if not target:
                continue
            sheet_root = ET.fromstring(archive.read(f"xl/{target.lstrip('/')}"))
            row_records: list[tuple[int, list[str]]] = []
            max_columns = 0
            for row_node in sheet_root.findall(".//main:sheetData/main:row", ns):
                values = xlsx_row_values(row_node, shared_strings, ns)
                if any(value.strip() for value in values):
                    row_number = int(row_node.attrib.get("r", str(len(row_records) + 1)))
                    row_records.append((row_number, values))
                    max_columns = max(max_columns, len(values))
            if not row_records:
                continue
            header_index = next((ix for ix, (_, values) in enumerate(row_records) if any(value.strip() for value in values)), 0)
            header_row_number, header_values = row_records[header_index]
            headers = normalize_xlsx_headers(header_values, max_columns)
            header_preview = ", ".join(headers)
            header_element = element_row(doc_id, order, "sheet_header", f"sheet_name: {sheet_name} | headers: {header_preview}", row_number=header_row_number)
            header_element["sheet_name"] = sheet_name
            header_element["section_title"] = sheet_name
            elements.append(header_element)
            order += 1
            data_rows = row_records[header_index + 1:] if len(row_records) > header_index + 1 else row_records[header_index:]
            for row_number, values in data_rows:
                padded = values + [""] * max(0, len(headers) - len(values))
                row = {headers[ix]: padded[ix] for ix in range(len(headers)) if padded[ix].strip() or not headers[ix].startswith("column_")}
                text = " | ".join(f"{key}: {value}" for key, value in row.items())
                element = element_row(doc_id, order, "sheet_row", text, table_json=json.dumps(row, default=str), row_number=row_number)
                element["sheet_name"] = sheet_name
                element["section_title"] = sheet_name
                elements.append(element)
                narrative_payload = {"sheet_name": sheet_name, **row}
                narratives.append(row_narrative(doc_id, row_number, "xlsx", narrative_payload, manifest))
                order += 1
        if not elements:
            elements.append(element_row(doc_id, 1, "sheet", "XLSX file parsed but no worksheet rows were found."))
    return elements, narratives


def load_xlsx_shared_strings(archive: zipfile.ZipFile) -> list[str]:
    try:
        root = ET.fromstring(archive.read("xl/sharedStrings.xml"))
    except KeyError:
        return []
    strings = []
    for si in root.findall(".//{http://schemas.openxmlformats.org/spreadsheetml/2006/main}si"):
        parts = [node.text or "" for node in si.findall(".//{http://schemas.openxmlformats.org/spreadsheetml/2006/main}t")]
        strings.append("".join(parts))
    return strings


def xlsx_cell_value(cell: ET.Element, shared_strings: list[str], ns: dict[str, str]) -> str:
    cell_type = cell.attrib.get("t", "")
    value_node = cell.find("main:v", ns)
    if value_node is None or value_node.text is None:
        inline = cell.find(".//main:is/main:t", ns)
        return inline.text if inline is not None and inline.text else ""
    raw = value_node.text
    if cell_type == "s":
        try:
            return shared_strings[int(raw)]
        except Exception:
            return raw
    return raw


def xlsx_row_values(row_node: ET.Element, shared_strings: list[str], ns: dict[str, str]) -> list[str]:
    values: list[str] = []
    current_index = 0
    for cell in row_node.findall("main:c", ns):
        ref = cell.attrib.get("r", "")
        target_index = xlsx_column_index(ref)
        while current_index < target_index:
            values.append("")
            current_index += 1
        values.append(xlsx_cell_value(cell, shared_strings, ns).strip())
        current_index += 1
    return values


def xlsx_column_index(cell_ref: str) -> int:
    letters = "".join(ch for ch in cell_ref if ch.isalpha()).upper()
    if not letters:
        return 0
    index = 0
    for ch in letters:
        index = index * 26 + (ord(ch) - 64)
    return max(index - 1, 0)


def normalize_xlsx_headers(header_values: list[str], max_columns: int) -> list[str]:
    headers: list[str] = []
    seen: dict[str, int] = {}
    padded = header_values + [""] * max(0, max_columns - len(header_values))
    for ix, raw in enumerate(padded, start=1):
        cleaned = raw.strip().lower()
        cleaned = "_".join(part for part in cleaned.replace("/", " ").replace("-", " ").split() if part)
        base = cleaned or f"column_{ix}"
        count = seen.get(base, 0)
        seen[base] = count + 1
        headers.append(base if count == 0 else f"{base}_{count + 1}")
    return headers


def extract_pdf_elements(file_path: Path, doc_id: str) -> tuple[list[dict[str, Any]], list[dict[str, Any]]]:
    """Extract page text from PDF using PyMuPDF when available."""
    try:
        import fitz  # type: ignore
    except Exception as exc:
        return [element_row(doc_id, 1, "pdf", f"PDF parsing unavailable: {exc}")], []
    elements = []
    ocr_used = False
    with fitz.open(file_path) as document:
        for page_index, page in enumerate(document, start=1):
            text = page.get_text("text").strip()
            if not text:
                text = extract_pdf_page_text_with_ocr(page)
                ocr_used = ocr_used or bool(text)
            if text:
                row = element_row(doc_id, page_index, "page", text)
                row["page_number"] = page_index
                row["section_title"] = "page_ocr" if ocr_used else "page_text"
                elements.append(row)
    if not elements:
        fallback = "PDF file parsed but no text was extracted."
        fallback += " OCR is unavailable or returned empty text."
        elements.append(element_row(doc_id, 1, "page", fallback))
    return elements, []


def extract_pdf_page_text_with_ocr(page: Any) -> str:
    """Attempt OCR on a PDF page using optional local dependencies."""
    try:
        import pytesseract  # type: ignore
        from PIL import Image  # type: ignore
    except Exception:
        return ""
    try:
        pix = page.get_pixmap(dpi=200)
    except Exception:
        try:
            pix = page.get_pixmap()
        except Exception:
            return ""
    try:
        if not shutil.which("tesseract"):
            default_tesseract = Path("C:/Program Files/Tesseract-OCR/tesseract.exe")
            if default_tesseract.exists():
                pytesseract.pytesseract.tesseract_cmd = str(default_tesseract)
        image = Image.frombytes("RGB", [pix.width, pix.height], pix.samples)
        text = pytesseract.image_to_string(image)
        return " ".join(text.split()).strip()
    except Exception:
        return ""


def extract_pptx_elements(file_path: Path, doc_id: str) -> tuple[list[dict[str, Any]], list[dict[str, Any]]]:
    """Read slide text from a PPTX package using stdlib zip/xml parsing."""
    slide_ns = {
        "a": "http://schemas.openxmlformats.org/drawingml/2006/main",
        "p": "http://schemas.openxmlformats.org/presentationml/2006/main",
    }
    elements = []
    with zipfile.ZipFile(file_path) as archive:
        slide_names = sorted(
            name for name in archive.namelist()
            if name.startswith("ppt/slides/slide") and name.endswith(".xml")
        )
        order = 1
        for slide_number, slide_name in enumerate(slide_names, start=1):
            root = ET.fromstring(archive.read(slide_name))
            slide_blocks = extract_pptx_blocks(root, slide_ns)
            for block in slide_blocks:
                row = element_row(doc_id, order, block["element_type"], block["text"])
                row["slide_number"] = slide_number
                row["section_title"] = f"slide_{slide_number}"
                elements.append(row)
                order += 1
    if not elements:
        elements.append(element_row(doc_id, 1, "slide", "PPTX file parsed but no slide text was extracted."))
    return elements, []


def extract_pptx_blocks(root: ET.Element, ns: dict[str, str]) -> list[dict[str, str]]:
    blocks: list[dict[str, str]] = []
    first_text_emitted = False
    for shape in root.findall(".//p:sp", ns):
        placeholder = shape.find(".//p:nvSpPr/p:nvPr/p:ph", ns)
        placeholder_type = placeholder.attrib.get("type", "").lower() if placeholder is not None else ""
        paragraphs = shape.findall(".//p:txBody/a:p", ns)
        paragraph_texts = []
        for paragraph in paragraphs:
            runs = [node.text or "" for node in paragraph.findall(".//a:t", ns)]
            text = " ".join(part.strip() for part in runs if part and part.strip()).strip()
            if text:
                paragraph_texts.append(text)
        if not paragraph_texts:
            continue
        if placeholder_type in {"title", "ctrtitle"}:
            blocks.append({"element_type": "slide_title", "text": " ".join(paragraph_texts)})
            first_text_emitted = True
            continue
        for text in paragraph_texts:
            if not first_text_emitted:
                blocks.append({"element_type": "slide_title", "text": text})
                first_text_emitted = True
            else:
                blocks.append({"element_type": "slide_body", "text": text})
    return blocks


def extract_html_elements(file_path: Path, doc_id: str) -> tuple[list[dict[str, Any]], list[dict[str, Any]]]:
    """Extract heading and paragraph text from HTML using stdlib HTMLParser."""
    parser = SimpleHTMLTextExtractor()
    parser.feed(file_path.read_text(encoding="utf-8", errors="replace"))
    elements = []
    for order, block in enumerate(parser.blocks, start=1):
        row = element_row(doc_id, order, block["tag"], block["text"])
        row["section_title"] = block["tag"]
        elements.append(row)
    if not elements:
        plain = " ".join(file_path.read_text(encoding="utf-8", errors="replace").split())
        if plain:
            elements.append(element_row(doc_id, 1, "html", plain[:5000]))
        else:
            elements.append(element_row(doc_id, 1, "html", "HTML file parsed but no visible text was extracted."))
    return elements, []


class SimpleHTMLTextExtractor(HTMLParser):
    """Collect visible block text from HTML without external dependencies."""

    BLOCK_TAGS = {"h1", "h2", "h3", "h4", "h5", "h6", "p", "li", "td", "th", "title"}
    SKIP_TAGS = {"script", "style"}

    def __init__(self) -> None:
        super().__init__()
        self.blocks: list[dict[str, str]] = []
        self._current_tag = ""
        self._buffer: list[str] = []
        self._skip_depth = 0

    def handle_starttag(self, tag: str, attrs: list[tuple[str, str | None]]) -> None:
        if tag in self.SKIP_TAGS:
            self._skip_depth += 1
        if tag in self.BLOCK_TAGS:
            self._flush()
            self._current_tag = tag

    def handle_endtag(self, tag: str) -> None:
        if tag in self.SKIP_TAGS and self._skip_depth:
            self._skip_depth -= 1
        if tag == self._current_tag:
            self._flush()

    def handle_data(self, data: str) -> None:
        if self._skip_depth:
            return
        text = data.strip()
        if text:
            self._buffer.append(text)

    def close(self) -> None:
        self._flush()
        super().close()

    def _flush(self) -> None:
        if self._buffer:
            self.blocks.append({
                "tag": self._current_tag or "html",
                "text": " ".join(self._buffer),
            })
            self._buffer = []


def element_row(doc_id: str, order: int, element_type: str, text: str, table_json: str = "", row_number: int | str = "") -> dict[str, Any]:
    return {
        "element_id": f"EL-{doc_id}-{order:04d}",
        "doc_id": doc_id,
        "element_type": element_type,
        "page_number": "",
        "slide_number": "",
        "sheet_name": "",
        "row_number": row_number,
        "section_title": element_type,
        "text": text,
        "image_path": "",
        "table_json": table_json,
        "bbox_json": "",
        "element_order": order,
    }


def row_narrative(doc_id: str, row_number: int, source_type: str, row: dict[str, Any], manifest: dict[str, Any]) -> dict[str, Any]:
    row_id = f"RN-{doc_id}-{row_number:04d}"
    return {
        "row_id": row_id,
        "source_table": source_type,
        "project_id": row.get("project_id", manifest.get("project_id", "")),
        "program_id": row.get("program_id", manifest.get("program_id", "")),
        "narrative": " | ".join(f"{key}: {value}" for key, value in row.items()),
        "access_scope": manifest.get("access_scope", "internal"),
        "active_flag": True,
    }


def chunk_elements(elements: list[dict[str, Any]], document: dict[str, Any], manifest: dict[str, Any], raw_file_id: str) -> list[dict[str, Any]]:
    """Create simple PM-aware chunks from extracted elements."""
    chunks: list[dict[str, Any]] = []
    buffer: list[str] = []
    order = 1
    max_words = 180
    for element in elements:
        words = str(element.get("text", "")).split()
        if buffer and len(buffer) + len(words) > max_words:
            chunks.append(chunk_row(document, raw_file_id, order, " ".join(buffer)))
            order += 1
            buffer = []
        buffer.extend(words)
        if len(buffer) >= max_words:
            chunks.append(chunk_row(document, raw_file_id, order, " ".join(buffer)))
            order += 1
            buffer = []
    if buffer:
        chunks.append(chunk_row(document, raw_file_id, order, " ".join(buffer)))
    return chunks


def chunk_row(document: dict[str, Any], raw_file_id: str, order: int, text: str) -> dict[str, Any]:
    status = "red" if " red " in f" {text.lower()} " else ""
    return {
        "chunk_id": f"CH-{document['doc_id']}-{order:04d}",
        "doc_id": document["doc_id"],
        "project_id": document.get("project_id", ""),
        "program_id": document.get("program_id", ""),
        "artifact_type": document.get("artifact_type", ""),
        "pm_domain": "ingested_artifact",
        "workstream": "",
        "chunk_text": text,
        "chunk_summary": text[:220],
        "chunk_order": order,
        "token_count": len(text.split()),
        "date_effective": document.get("created_at", ""),
        "reporting_week": document.get("reporting_week", ""),
        "status_color": status,
        "risk_level": "",
        "issue_severity": "",
        "evidence_strength": "medium",
        "confidentiality": document.get("confidentiality", "internal"),
        "access_scope": document.get("access_scope", "internal"),
        "active_flag": True,
        "evidence_id": raw_file_id,
    }


def get_ingestion_status() -> dict[str, Any]:
    return read_json(DIRS["logs"] / "ingestion" / "last_ingestion_report.json", {"status": "not_run"})


def list_ingestion_errors() -> list[dict[str, Any]]:
    return get_ingestion_status().get("errors", [])
