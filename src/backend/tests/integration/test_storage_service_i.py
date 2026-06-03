from __future__ import annotations

from io import BytesIO
from pathlib import Path

import pytest
from werkzeug.datastructures import FileStorage

from participium.services.storage_service import LocalFileStorageService, StorageService


pytestmark = pytest.mark.integration


# ---------------------------------------------------------------------------
# StorageService — base / null implementation.
# ---------------------------------------------------------------------------

class TestStorageServiceBase:
    def test_save_returns_simulated_file(self):
        service = StorageService()
        upload = FileStorage(stream=BytesIO(b"x"), filename="anything.txt")

        result = service.save(upload)

        assert result == "simulated-file"


# ---------------------------------------------------------------------------
# LocalFileStorageService.
# ---------------------------------------------------------------------------

def _upload(filename: str | None, content: bytes = b"hello world") -> FileStorage:
    return FileStorage(stream=BytesIO(content), filename=filename)


class TestLocalFileStorageServiceInit:
    def test_creates_media_root_if_missing(self, tmp_path: Path):
        target = tmp_path / "media" / "uploads"
        assert not target.exists()

        LocalFileStorageService(target)

        assert target.is_dir()

    def test_does_not_fail_when_media_root_already_exists(self, tmp_path: Path):
        target = tmp_path / "already_there"
        target.mkdir()

        # Should not raise on re-entry.
        LocalFileStorageService(target)

        assert target.is_dir()


class TestLocalFileStorageServiceSave:
    def test_saves_file_to_disk(self, tmp_path: Path):
        service = LocalFileStorageService(tmp_path)
        upload = _upload("photo.jpg", b"binary-content")

        relative_name = service.save(upload)

        saved_path = tmp_path / relative_name
        assert saved_path.is_file()
        assert saved_path.read_bytes() == b"binary-content"

    def test_returned_name_includes_uuid_prefix_and_original_name(self, tmp_path: Path):
        service = LocalFileStorageService(tmp_path)
        upload = _upload("photo.jpg")

        relative_name = service.save(upload)

        # Format: "<32-hex>_<safe_filename>"
        prefix, _, original = relative_name.partition("_")
        assert len(prefix) == 32
        assert all(c in "0123456789abcdef" for c in prefix)
        assert original == "photo.jpg"

    def test_each_save_produces_a_unique_filename(self, tmp_path: Path):
        service = LocalFileStorageService(tmp_path)

        first = service.save(_upload("photo.jpg", b"first"))
        second = service.save(_upload("photo.jpg", b"second"))

        assert first != second
        assert (tmp_path / first).read_bytes() == b"first"
        assert (tmp_path / second).read_bytes() == b"second"

    def test_unsafe_filename_is_sanitized(self, tmp_path: Path):
        service = LocalFileStorageService(tmp_path)
        upload = _upload("../../etc/passwd")

        relative_name = service.save(upload)

        # `secure_filename` strips path traversal characters.
        assert ".." not in relative_name
        assert "/" not in relative_name
        assert "\\" not in relative_name
        assert (tmp_path / relative_name).is_file()

    def test_none_filename_falls_back_to_default(self, tmp_path: Path):
        service = LocalFileStorageService(tmp_path)
        upload = _upload(None, b"payload")

        relative_name = service.save(upload)

        assert relative_name.endswith("attachment.bin")
        assert (tmp_path / relative_name).read_bytes() == b"payload"
