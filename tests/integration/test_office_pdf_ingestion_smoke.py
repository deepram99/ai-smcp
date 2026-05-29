import json
import zipfile
from pathlib import Path

import fitz

from py_backend import parse_documents
from py_backend.parse_documents import submit_ingestion_batch
from py_backend.retrieval_core import retrieve
from py_backend.storage import read_rows


def test_docx_xlsx_pdf_ingestion_batch(tmp_path: Path):
    batch = tmp_path / "batch_office_pdf"
    files_root = batch / "files" / "P200"
    (files_root / "docs").mkdir(parents=True)
    (files_root / "sheets").mkdir(parents=True)
    (files_root / "pdf").mkdir(parents=True)

    docx_path = files_root / "docs" / "p200_update.docx"
    xlsx_path = files_root / "sheets" / "p200_actions.xlsx"
    pdf_path = files_root / "pdf" / "p200_summary.pdf"

    build_minimal_docx(docx_path, ["P200 remains red due to API timeout.", "Weekend replay depends on P100 refresh."])
    build_minimal_xlsx(
        xlsx_path,
        headers=["Action ID", "Project ID", "", "Owner", "Owner"],
        rows=[["A-301", "P200", "Weekend replay after dependency clearance", "Avery Patel", "Backup Owner"]],
    )
    build_minimal_pdf(pdf_path, "PDF briefing: P200 red because IAM role mapping remains incomplete.")

    manifest_rows = [
        {
            "source_file_id": "TMP-DOCX-001",
            "relative_path": "P200/docs/p200_update.docx",
            "project_id": "P200",
            "program_id": "PGM-APEX",
            "artifact_type": "status_note",
            "source_system": "pytest",
            "created_by": "pytest",
            "created_at": "2026-05-25",
            "reporting_week": "2026-05-25",
            "confidentiality": "internal",
            "access_scope": "internal",
            "authoritative_flag": True,
        },
        {
            "source_file_id": "TMP-XLSX-001",
            "relative_path": "P200/sheets/p200_actions.xlsx",
            "project_id": "P200",
            "program_id": "PGM-APEX",
            "artifact_type": "action_log",
            "source_system": "pytest",
            "created_by": "pytest",
            "created_at": "2026-05-25",
            "reporting_week": "2026-05-25",
            "confidentiality": "internal",
            "access_scope": "internal",
            "authoritative_flag": True,
        },
        {
            "source_file_id": "TMP-PDF-001",
            "relative_path": "P200/pdf/p200_summary.pdf",
            "project_id": "P200",
            "program_id": "PGM-APEX",
            "artifact_type": "briefing",
            "source_system": "pytest",
            "created_by": "pytest",
            "created_at": "2026-05-25",
            "reporting_week": "2026-05-25",
            "confidentiality": "internal",
            "access_scope": "internal",
            "authoritative_flag": True,
        },
    ]
    manifest_path = batch / "manifest.jsonl"
    manifest_path.write_text("\n".join(json.dumps(row) for row in manifest_rows), encoding="utf-8")

    report = submit_ingestion_batch(str(batch), data_mode="smoke")
    assert report["failed_file_count"] == 0
    assert report["unsupported_file_count"] == 0
    assert report["processed_file_count"] == 3

    results = retrieve("weekend replay after dependency clearance", "smoke", "restricted")
    ids = {row["id"] for row in results["reranked"]}
    assert "TMP-DOCX-001" in ids or "TMP-XLSX-001" in ids

    processed_elements = read_rows(Path("C:/ai-smcp/data/processed/document_elements.parquet"))
    xlsx_rows = [row for row in processed_elements if row.get("doc_id") == "DOC-TMP-XLSX-001"]
    assert any(row.get("element_type") == "sheet_header" and "action_id, project_id, column_3, owner, owner_2" in row.get("text", "") for row in xlsx_rows)
    assert any(
        row.get("element_type") == "sheet_row"
        and row.get("sheet_name") == "Sheet1"
        and "action_id: A-301" in row.get("text", "")
        and "column_3: Weekend replay after dependency clearance" in row.get("text", "")
        and "owner_2: Backup Owner" in row.get("text", "")
        for row in xlsx_rows
    )

    processed_rows = read_rows(Path("C:/ai-smcp/data/processed/row_narratives.parquet"))
    assert any(
        row.get("source_table") == "xlsx"
        and "sheet_name: Sheet1" in row.get("narrative", "")
        and "owner_2: Backup Owner" in row.get("narrative", "")
        for row in processed_rows
    )


def test_pdf_ocr_fallback_is_used_when_page_text_is_empty(monkeypatch, tmp_path: Path):
    batch = tmp_path / "batch_pdf_ocr"
    files_root = batch / "files" / "P200" / "pdf"
    files_root.mkdir(parents=True)
    pdf_path = files_root / "scan_like.pdf"
    build_minimal_pdf(pdf_path, "")

    manifest_rows = [
        {
            "source_file_id": "TMP-PDF-OCR-001",
            "relative_path": "P200/pdf/scan_like.pdf",
            "project_id": "P200",
            "program_id": "PGM-APEX",
            "artifact_type": "briefing",
            "source_system": "pytest",
            "created_by": "pytest",
            "created_at": "2026-05-25",
            "reporting_week": "2026-05-25",
            "confidentiality": "internal",
            "access_scope": "internal",
            "authoritative_flag": True,
        },
    ]
    (batch / "manifest.jsonl").write_text("\n".join(json.dumps(row) for row in manifest_rows), encoding="utf-8")

    original_get_text = fitz.Page.get_text

    def fake_get_text(self, mode: str, *args, **kwargs):  # noqa: ANN001
        if mode == "text":
            return ""
        return original_get_text(self, mode, *args, **kwargs)

    monkeypatch.setattr(fitz.Page, "get_text", fake_get_text)
    monkeypatch.setattr(parse_documents, "extract_pdf_page_text_with_ocr", lambda page: "OCR fallback extracted this line.")

    report = submit_ingestion_batch(str(batch), data_mode="smoke")
    assert report["failed_file_count"] == 0
    assert report["processed_file_count"] == 1

    processed_elements = read_rows(Path("C:/ai-smcp/data/processed/document_elements.parquet"))
    pdf_rows = [row for row in processed_elements if row.get("doc_id") == "DOC-TMP-PDF-OCR-001"]
    assert any("OCR fallback extracted this line." in row.get("text", "") for row in pdf_rows)
    assert any(row.get("section_title") == "page_ocr" for row in pdf_rows)


def build_minimal_docx(path: Path, paragraphs: list[str]) -> None:
    content_types = """<?xml version="1.0" encoding="UTF-8" standalone="yes"?>
<Types xmlns="http://schemas.openxmlformats.org/package/2006/content-types">
  <Default Extension="rels" ContentType="application/vnd.openxmlformats-package.relationships+xml"/>
  <Default Extension="xml" ContentType="application/xml"/>
  <Override PartName="/word/document.xml" ContentType="application/vnd.openxmlformats-officedocument.wordprocessingml.document.main+xml"/>
</Types>"""
    rels = """<?xml version="1.0" encoding="UTF-8" standalone="yes"?>
<Relationships xmlns="http://schemas.openxmlformats.org/package/2006/relationships">
  <Relationship Id="rId1" Type="http://schemas.openxmlformats.org/officeDocument/2006/relationships/officeDocument" Target="word/document.xml"/>
</Relationships>"""
    paragraph_xml = "".join(
        f"<w:p><w:r><w:t>{escape_xml(text)}</w:t></w:r></w:p>"
        for text in paragraphs
    )
    document = f"""<?xml version="1.0" encoding="UTF-8" standalone="yes"?>
<w:document xmlns:w="http://schemas.openxmlformats.org/wordprocessingml/2006/main">
  <w:body>{paragraph_xml}</w:body>
</w:document>"""
    with zipfile.ZipFile(path, "w") as archive:
        archive.writestr("[Content_Types].xml", content_types)
        archive.writestr("_rels/.rels", rels)
        archive.writestr("word/document.xml", document)


def build_minimal_xlsx(path: Path, headers: list[str], rows: list[list[str]]) -> None:
    content_types = """<?xml version="1.0" encoding="UTF-8" standalone="yes"?>
<Types xmlns="http://schemas.openxmlformats.org/package/2006/content-types">
  <Default Extension="rels" ContentType="application/vnd.openxmlformats-package.relationships+xml"/>
  <Default Extension="xml" ContentType="application/xml"/>
  <Override PartName="/xl/workbook.xml" ContentType="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet.main+xml"/>
  <Override PartName="/xl/worksheets/sheet1.xml" ContentType="application/vnd.openxmlformats-officedocument.spreadsheetml.worksheet+xml"/>
  <Override PartName="/xl/sharedStrings.xml" ContentType="application/vnd.openxmlformats-officedocument.spreadsheetml.sharedStrings+xml"/>
</Types>"""
    rels = """<?xml version="1.0" encoding="UTF-8" standalone="yes"?>
<Relationships xmlns="http://schemas.openxmlformats.org/package/2006/relationships">
  <Relationship Id="rId1" Type="http://schemas.openxmlformats.org/officeDocument/2006/relationships/officeDocument" Target="xl/workbook.xml"/>
</Relationships>"""
    workbook = """<?xml version="1.0" encoding="UTF-8" standalone="yes"?>
<workbook xmlns="http://schemas.openxmlformats.org/spreadsheetml/2006/main" xmlns:r="http://schemas.openxmlformats.org/officeDocument/2006/relationships">
  <sheets>
    <sheet name="Sheet1" sheetId="1" r:id="rId1"/>
  </sheets>
</workbook>"""
    workbook_rels = """<?xml version="1.0" encoding="UTF-8" standalone="yes"?>
<Relationships xmlns="http://schemas.openxmlformats.org/package/2006/relationships">
  <Relationship Id="rId1" Type="http://schemas.openxmlformats.org/officeDocument/2006/relationships/worksheet" Target="worksheets/sheet1.xml"/>
</Relationships>"""
    strings = headers + [value for row in rows for value in row]
    unique_strings = []
    for value in strings:
        if value not in unique_strings:
            unique_strings.append(value)
    shared_strings = """<?xml version="1.0" encoding="UTF-8" standalone="yes"?>
<sst xmlns="http://schemas.openxmlformats.org/spreadsheetml/2006/main" count="{count}" uniqueCount="{count}">
{items}
</sst>""".format(
        count=len(unique_strings),
        items="".join(f"<si><t>{escape_xml(value)}</t></si>" for value in unique_strings),
    )
    index = {value: ix for ix, value in enumerate(unique_strings)}
    all_rows = [headers] + rows
    row_xml = []
    for row_number, row in enumerate(all_rows, start=1):
        cells = []
        for col_index, value in enumerate(row, start=1):
            col = chr(64 + col_index)
            cells.append(f'<c r="{col}{row_number}" t="s"><v>{index[value]}</v></c>')
        row_xml.append(f'<row r="{row_number}">{"".join(cells)}</row>')
    worksheet = """<?xml version="1.0" encoding="UTF-8" standalone="yes"?>
<worksheet xmlns="http://schemas.openxmlformats.org/spreadsheetml/2006/main">
  <sheetData>{rows}</sheetData>
</worksheet>""".format(rows="".join(row_xml))
    with zipfile.ZipFile(path, "w") as archive:
        archive.writestr("[Content_Types].xml", content_types)
        archive.writestr("_rels/.rels", rels)
        archive.writestr("xl/workbook.xml", workbook)
        archive.writestr("xl/_rels/workbook.xml.rels", workbook_rels)
        archive.writestr("xl/worksheets/sheet1.xml", worksheet)
        archive.writestr("xl/sharedStrings.xml", shared_strings)


def build_minimal_pdf(path: Path, text: str) -> None:
    document = fitz.open()
    page = document.new_page()
    page.insert_text((72, 72), text)
    document.save(path)
    document.close()


def escape_xml(text: str) -> str:
    return (
        text.replace("&", "&amp;")
        .replace("<", "&lt;")
        .replace(">", "&gt;")
    )
