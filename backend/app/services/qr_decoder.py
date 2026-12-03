import cv2
import numpy as np
from typing import Optional
from io import BytesIO

from PIL import Image, UnidentifiedImageError

from app.core.config import settings

# Magic numbers of the formats we accept. The extension and Content-Type are client-controlled, so the bytes decide.
_SIGNATURES = {
    b"\x89PNG\r\n\x1a\n": "PNG",
    b"\xff\xd8\xff": "JPEG",
    b"GIF87a": "GIF",
    b"GIF89a": "GIF",
    b"BM": "BMP",
}
_MAX_SIDE_FOR_DETECTION = 2000  # larger photos are downscaled; QR codes stay readable and CPU time stays bounded


class InvalidQRImage(ValueError):
    """Raised with a message that is safe to show the user."""


def _sniff_format(data: bytes) -> Optional[str]:
    if data[:4] == b"RIFF" and data[8:12] == b"WEBP":
        return "WEBP"
    for sig, fmt in _SIGNATURES.items():
        if data.startswith(sig):
            return fmt
    return None


def load_qr_image(image_bytes: bytes) -> np.ndarray:
    """Validate an uploaded image (size, real format, dimensions) and return a BGR array ready for decoding.

    Everything here runs before any full decode, so oversized files and decompression bombs are rejected cheaply.
    """
    if not image_bytes:
        raise InvalidQRImage("Uploaded QR image file is empty.")
    if len(image_bytes) > settings.MAX_QR_UPLOAD_BYTES:
        raise InvalidQRImage(f"Image is too large (max {settings.MAX_QR_UPLOAD_BYTES // (1024 * 1024)} MB).")

    sniffed = _sniff_format(image_bytes)
    if not sniffed:
        raise InvalidQRImage("Unsupported file type. Upload a PNG, JPEG, GIF, WEBP or BMP image.")

    try:
        img = Image.open(BytesIO(image_bytes))  # lazy: reads the header only
        if img.format != sniffed:
            raise InvalidQRImage("The file content does not match a supported image format.")
        width, height = img.size
        if width < 1 or height < 1 or width * height > settings.MAX_QR_IMAGE_PIXELS:
            raise InvalidQRImage("Image dimensions are too large to process.")
        img.seek(0)  # first frame of an animated GIF/WEBP
        img.draft("RGB", (_MAX_SIDE_FOR_DETECTION, _MAX_SIDE_FOR_DETECTION))  # cheap JPEG downscale while decoding
        img = img.convert("RGB")
        img.thumbnail((_MAX_SIDE_FOR_DETECTION, _MAX_SIDE_FOR_DETECTION))
    except InvalidQRImage:
        raise
    except (UnidentifiedImageError, OSError, ValueError, Image.DecompressionBombError, EOFError, SyntaxError):
        raise InvalidQRImage("The image is corrupted or could not be read.")

    return cv2.cvtColor(np.array(img), cv2.COLOR_RGB2BGR)


_qreader = None  # loading the QReader model is slow; build it once, on first use


def _get_qreader():
    global _qreader
    if _qreader is None:
        from qreader import QReader
        _qreader = QReader()
    return _qreader


class QRDecoderService:
    @staticmethod
    def decode_qr_image_bytes(image_bytes: bytes) -> Optional[str]:
        """
        Validates the upload, then decodes a QR code with OpenCV, preprocessing, and pyzbar/QReader fallbacks.
        Raises InvalidQRImage for files that are not acceptable images.
        """
        img = load_qr_image(image_bytes)

        try:
            detector = cv2.QRCodeDetector()

            # 1. Primary: Color image decode
            decoded_text, _, _ = detector.detectAndDecode(img)
            if decoded_text and decoded_text.strip():
                return decoded_text.strip()

            # 2. Grayscale + Contrast Enhancement
            gray = cv2.cvtColor(img, cv2.COLOR_BGR2GRAY)
            decoded_text_gray, _, _ = detector.detectAndDecode(gray)
            if decoded_text_gray and decoded_text_gray.strip():
                return decoded_text_gray.strip()

            # 3. Threshold Binarization
            _, thresh = cv2.threshold(gray, 127, 255, cv2.THRESH_BINARY)
            decoded_text_thresh, _, _ = detector.detectAndDecode(thresh)
            if decoded_text_thresh and decoded_text_thresh.strip():
                return decoded_text_thresh.strip()

            # 4. Pyzbar fallback
            try:
                from pyzbar.pyzbar import decode as pyzbar_decode
                for obj in pyzbar_decode(img):
                    data = obj.data.decode('utf-8', errors='ignore')
                    if data and data.strip():
                        return data.strip()
                for obj in pyzbar_decode(gray):
                    data = obj.data.decode('utf-8', errors='ignore')
                    if data and data.strip():
                        return data.strip()
            except Exception:
                pass

            # 5. QReader fallback if installed
            try:
                rgb_img = cv2.cvtColor(img, cv2.COLOR_BGR2RGB)
                decoded_qreader = _get_qreader().detect_and_decode(image=rgb_img)
                if decoded_qreader and len(decoded_qreader) > 0 and decoded_qreader[0]:
                    return decoded_qreader[0].strip()
            except Exception:
                pass

        except Exception as e:
            print(f"QR decode error: {e}")

        return None

qr_decoder = QRDecoderService()
