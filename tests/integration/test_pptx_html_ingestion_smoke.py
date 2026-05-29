import json
import zipfile
from pathlib import Path

from py_backend.parse_documents import submit_ingestion_batch
from py_backend.retrieval_core import retrieve
from py_backend.storage import read_rows


def test_pptx_html_ingestion_batch(tmp_path: Path):
    batch = tmp_path / "batch_pptx_html"
    files_root = batch / "files" / "P200"
    (files_root / "decks").mkdir(parents=True)
    (files_root / "html").mkdir(parents=True)

    pptx_path = files_root / "decks" / "p200_steerco.pptx"
    html_path = files_root / "html" / "p200_status.html"

    build_minimal_pptx(
        pptx_path,
        [
            "P200 steerco update",
            "Weekend UAT replay depends on P100 refresh and P400 role mapping completion.",
        ],
    )
    html_path.write_text(
        """
        <html>
          <head><title>P200 Status</title></head>
          <body>
            <h1>P200 Delivery Status</h1>
            <p>P200 remains red because journal approval API timeout persists.</p>
            <p>Weekend replay can proceed after dependency clearance.</p>
          </body>
        </html>
        """,
        encoding="utf-8",
    )

    manifest_rows = [
        {
            "source_file_id": "TMP-PPTX-001",
            "relative_path": "P200/decks/p200_steerco.pptx",
            "project_id": "P200",
            "program_id": "PGM-APEX",
            "artifact_type": "status_deck",
            "source_system": "pytest",
            "created_by": "pytest",
            "created_at": "2026-05-25",
            "reporting_week": "2026-05-25",
            "confidentiality": "internal",
            "access_scope": "internal",
            "authoritative_flag": True,
        },
        {
            "source_file_id": "TMP-HTML-001",
            "relative_path": "P200/html/p200_status.html",
            "project_id": "P200",
            "program_id": "PGM-APEX",
            "artifact_type": "status_page",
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

    report = submit_ingestion_batch(str(batch), data_mode="smoke")
    assert report["status"] == "completed"
    assert report["processed_file_count"] == 2

    results = retrieve("weekend UAT replay depends on P100 refresh", "smoke", "restricted")
    ids = {row["id"] for row in results["reranked"]}
    assert "TMP-PPTX-001" in ids or "TMP-HTML-001" in ids

    processed_elements = read_rows(Path("C:/ai-smcp/data/processed/document_elements.parquet"))
    pptx_rows = [row for row in processed_elements if row.get("doc_id") == "DOC-TMP-PPTX-001"]
    assert any(row.get("element_type") == "slide_title" and "P200 steerco update" in row.get("text", "") for row in pptx_rows)
    assert any(
        row.get("element_type") == "slide_body"
        and "Weekend UAT replay depends on P100 refresh and P400 role mapping completion." in row.get("text", "")
        for row in pptx_rows
    )


def build_minimal_pptx(path: Path, texts: list[str]) -> None:
    content_types = """<?xml version="1.0" encoding="UTF-8" standalone="yes"?>
<Types xmlns="http://schemas.openxmlformats.org/package/2006/content-types">
  <Default Extension="rels" ContentType="application/vnd.openxmlformats-package.relationships+xml"/>
  <Default Extension="xml" ContentType="application/xml"/>
  <Override PartName="/ppt/presentation.xml" ContentType="application/vnd.openxmlformats-officedocument.presentationml.presentation.main+xml"/>
  <Override PartName="/ppt/slides/slide1.xml" ContentType="application/vnd.openxmlformats-officedocument.presentationml.slide+xml"/>
</Types>"""
    rels = """<?xml version="1.0" encoding="UTF-8" standalone="yes"?>
<Relationships xmlns="http://schemas.openxmlformats.org/package/2006/relationships">
  <Relationship Id="rId1" Type="http://schemas.openxmlformats.org/officeDocument/2006/relationships/officeDocument" Target="ppt/presentation.xml"/>
</Relationships>"""
    presentation = """<?xml version="1.0" encoding="UTF-8" standalone="yes"?>
<p:presentation xmlns:p="http://schemas.openxmlformats.org/presentationml/2006/main" xmlns:r="http://schemas.openxmlformats.org/officeDocument/2006/relationships">
  <p:sldIdLst>
    <p:sldId id="256" r:id="rId1"/>
  </p:sldIdLst>
</p:presentation>"""
    presentation_rels = """<?xml version="1.0" encoding="UTF-8" standalone="yes"?>
<Relationships xmlns="http://schemas.openxmlformats.org/package/2006/relationships">
  <Relationship Id="rId1" Type="http://schemas.openxmlformats.org/officeDocument/2006/relationships/slide" Target="slides/slide1.xml"/>
</Relationships>"""
    slide_text = "".join(f"<a:p><a:r><a:t>{escape_xml(text)}</a:t></a:r></a:p>" for text in texts)
    slide = f"""<?xml version="1.0" encoding="UTF-8" standalone="yes"?>
<p:sld xmlns:a="http://schemas.openxmlformats.org/drawingml/2006/main" xmlns:p="http://schemas.openxmlformats.org/presentationml/2006/main">
  <p:cSld>
    <p:spTree>
      <p:sp>
        <p:txBody>{slide_text}</p:txBody>
      </p:sp>
    </p:spTree>
  </p:cSld>
</p:sld>"""
    with zipfile.ZipFile(path, "w") as archive:
        archive.writestr("[Content_Types].xml", content_types)
        archive.writestr("_rels/.rels", rels)
        archive.writestr("ppt/presentation.xml", presentation)
        archive.writestr("ppt/_rels/presentation.xml.rels", presentation_rels)
        archive.writestr("ppt/slides/slide1.xml", slide)


def escape_xml(text: str) -> str:
    return (
        text.replace("&", "&amp;")
        .replace("<", "&lt;")
        .replace(">", "&gt;")
    )
