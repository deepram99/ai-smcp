from py_backend.parse_documents import submit_ingestion_batch
from py_backend.retrieval_core import retrieve


def test_real_txt_csv_json_ingestion_batch():
    report = submit_ingestion_batch("C:/ai-smcp/data/inbox/batch_real_smoke", data_mode="smoke")
    assert report["status"] == "completed"
    assert report["failed_file_count"] == 0
    assert report["unsupported_file_count"] == 0

    results = retrieve("weekend UAT replay after dependency clearance", "smoke", "restricted")
    ids = {row["id"] for row in results["reranked"]}
    assert "REAL-P200-TXT-001" in ids

