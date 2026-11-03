import cv2
import numpy as np
from typing import Optional
from io import BytesIO

class QRDecoderService:
    @staticmethod
    def decode_qr_image_bytes(image_bytes: bytes) -> Optional[str]:
        """
        Decodes a QR code image from raw file bytes using OpenCV, PIL preprocessing, and pyzbar fallback.
        """
        if not image_bytes:
            return None

        try:
            # Load OpenCV image
            np_arr = np.frombuffer(image_bytes, np.uint8)
            img = cv2.imdecode(np_arr, cv2.IMREAD_COLOR)

            # PIL fallback if OpenCV imdecode returns None (e.g. WEBP, TIFF, or non-standard formats)
            if img is None:
                try:
                    from PIL import Image
                    pil_img = Image.open(BytesIO(image_bytes)).convert("RGB")
                    img = cv2.cvtColor(np.array(pil_img), cv2.COLOR_RGB2BGR)
                except Exception:
                    pass

            if img is None:
                return None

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
                from qreader import QReader
                qreader = QReader()
                rgb_img = cv2.cvtColor(img, cv2.COLOR_BGR2RGB)
                decoded_qreader = qreader.detect_and_decode(image=rgb_img)
                if decoded_qreader and len(decoded_qreader) > 0 and decoded_qreader[0]:
                    return decoded_qreader[0].strip()
            except Exception:
                pass

        except Exception as e:
            print(f"QR decode error: {e}")
            pass

        return None

qr_decoder = QRDecoderService()
