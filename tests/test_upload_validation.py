import io
from pathlib import Path
import pytest
from app import create_app


@pytest.fixture
def client():
    app = create_app()
    app.config["TESTING"] = True
    with app.test_client() as client:
        yield client


def test_index_page(client):
    """Verify upload page renders with expected elements."""
    response = client.get("/")
    assert response.status_code == 200
    assert b"Upload SRS Document" in response.data
    assert b".docx" in response.data


@pytest.mark.parametrize("invalid_filename", [
    "sample.pdf",
    "document.doc",
    "notes.txt",
    "image.jpg",
    "diagram.png",
    "script.py",
    "archive.zip",
    "document.docx.pdf",
])
def test_reject_invalid_file_types(client, invalid_filename):
    """Verify rejection of non-docx files."""
    data = {
        "file": (io.BytesIO(b"dummy binary content"), invalid_filename)
    }
    response = client.post(
        "/upload",
        data=data,
        content_type="multipart/form-data",
        headers={"Accept": "application/json"}
    )
    assert response.status_code == 400
    json_data = response.get_json()
    assert json_data["status"] == "error"
    assert json_data["message"] == "Please upload a DOCX file."


def test_reject_empty_file(client):
    """Verify rejection of empty files."""
    data = {
        "file": (io.BytesIO(b""), "empty.docx")
    }
    response = client.post(
        "/upload",
        data=data,
        content_type="multipart/form-data",
        headers={"Accept": "application/json"}
    )
    assert response.status_code == 400
    json_data = response.get_json()
    assert json_data["status"] == "error"
    assert json_data["message"] == "Document appears to be empty."


def test_reject_missing_file_key(client):
    """Verify rejection when no file is provided in request."""
    response = client.post(
        "/upload",
        data={},
        content_type="multipart/form-data",
        headers={"Accept": "application/json"}
    )
    assert response.status_code == 400
    json_data = response.get_json()
    assert json_data["status"] == "error"
    assert json_data["message"] == "Please select a file to upload."


def test_accept_valid_docx_file(client):
    """Verify successful upload and storage of valid .docx file."""
    test_filename = "test_specification.docx"
    test_content = b"PK\x03\x04valid-docx-content-stream"
    data = {
        "file": (io.BytesIO(test_content), test_filename)
    }
    response = client.post(
        "/upload",
        data=data,
        content_type="multipart/form-data",
        headers={"Accept": "application/json"}
    )
    assert response.status_code == 200
    json_data = response.get_json()
    assert json_data["status"] == "success"
    assert json_data["filename"] == test_filename

    # Confirm file exists on disk inside uploads/
    saved_path = Path("uploads") / test_filename
    assert saved_path.exists()
    assert saved_path.stat().st_size == len(test_content)

    # Clean up test file
    saved_path.unlink()
