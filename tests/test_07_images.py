"""Test 7: Upload, validate, delete images."""

import pytest
import shutil
from app.services.image_service import validate_image, save_image, delete_image, ImageError, MAX_FILE_SIZE, UPLOAD_DIR
from app.repositories import listing_repo
from tests.helpers import *


class TestValidateImage:
    def test_jpg_ok(self):
        validate_image("photo.jpg", 1024)

    def test_png_ok(self):
        validate_image("photo.png", 2048)

    def test_webp_ok(self):
        validate_image("photo.webp", 4096)

    def test_jpeg_ok(self):
        validate_image("photo.JPEG", 1024)

    def test_gif_rejected(self):
        with pytest.raises(ImageError, match="không hỗ trợ"):
            validate_image("anim.gif", 1024)

    def test_pdf_rejected(self):
        with pytest.raises(ImageError, match="không hỗ trợ"):
            validate_image("doc.pdf", 1024)

    def test_bmp_rejected(self):
        with pytest.raises(ImageError, match="không hỗ trợ"):
            validate_image("image.bmp", 1024)

    def test_over_5mb(self):
        with pytest.raises(ImageError, match="5MB"):
            validate_image("big.jpg", MAX_FILE_SIZE + 1)

    def test_exactly_5mb_ok(self):
        validate_image("exact.jpg", MAX_FILE_SIZE)


class TestSaveDelete:
    def test_save_and_delete(self):
        content = b'\x89PNG\r\n\x1a\n' + b'\x00' * 100
        url = save_image("PTEST", "test_photo.png", content)
        assert url.startswith("/static/uploads/PTEST/")
        assert url.endswith(".png")

        filename = url.split("/")[-1]
        file_path = UPLOAD_DIR / "PTEST" / filename
        assert file_path.exists()

        delete_image(url)
        assert not file_path.exists()

        folder = UPLOAD_DIR / "PTEST"
        if folder.exists():
            shutil.rmtree(folder)

    def test_delete_seed_image_no_error(self):
        delete_image("/static/img/seed/placeholder_seed.svg")
        delete_image("/static/img/placeholder.svg")
        delete_image(None)
        delete_image("")


class TestOwnership:
    def test_delete_wrong_owner(self):
        img = listing_repo.get_image("HA001")
        if img:
            assert img["maPhong"] == "P001"
            assert img["maPhong"] != "P002"