import cv2
import numpy as np

from paddleocr import PaddleOCR


class OCRService:
    """
    License plate OCR service using PaddleOCR 3.x.

    The service:
    - Accepts OpenCV images
    - Ensures the image is a valid 3-channel BGR image
    - Runs PaddleOCR
    - Extracts detected text
    - Returns the best plate text
    - Never crashes the complete video pipeline because of
      one invalid plate crop
    """

    def __init__(self):

        self.ocr = PaddleOCR(
            lang="en",
            enable_mkldnn=False,
        )

    def read_plate(self, image):

        # --------------------------------------------------
        # Validate input
        # --------------------------------------------------

        if image is None:
            return None

        if not isinstance(image, np.ndarray):
            return None

        if image.size == 0:
            return None

        # --------------------------------------------------
        # Make sure image is uint8
        # --------------------------------------------------

        if image.dtype != np.uint8:

            image = np.clip(
                image,
                0,
                255
            ).astype(np.uint8)

        # --------------------------------------------------
        # PaddleOCR requires a proper image
        # --------------------------------------------------

        if len(image.shape) == 2:

            # Grayscale -> BGR

            image = cv2.cvtColor(
                image,
                cv2.COLOR_GRAY2BGR
            )

        elif len(image.shape) == 3:

            # Handle images with unexpected channels

            channels = image.shape[2]

            if channels == 1:

                image = cv2.cvtColor(
                    image,
                    cv2.COLOR_GRAY2BGR
                )

            elif channels == 4:

                image = cv2.cvtColor(
                    image,
                    cv2.COLOR_BGRA2BGR
                )

            elif channels != 3:

                return None

        else:

            return None

        # --------------------------------------------------
        # Ensure valid dimensions
        # --------------------------------------------------

        height, width = image.shape[:2]

        if height < 5 or width < 10:
            return None

        # --------------------------------------------------
        # Make memory contiguous
        # --------------------------------------------------

        image = np.ascontiguousarray(
            image
        )

        # --------------------------------------------------
        # Run PaddleOCR
        # --------------------------------------------------

        try:

            result = self.ocr.predict(
                image
            )

        except Exception as error:

            print(
                f"OCR warning: {error}"
            )

            return None

        # --------------------------------------------------
        # Extract text
        # --------------------------------------------------

        return self._extract_text(
            result
        )

    # ======================================================
    # Extract OCR Text
    # ======================================================

    def _extract_text(self, result):

        if result is None:
            return None

        texts = []
        scores = []

        try:

            # PaddleOCR 3.x returns a list of OCR result
            # objects/dictionaries.

            for item in result:

                # ------------------------------------------
                # Dictionary-style result
                # ------------------------------------------

                if isinstance(item, dict):

                    rec_texts = item.get(
                        "rec_texts",
                        []
                    )

                    rec_scores = item.get(
                        "rec_scores",
                        []
                    )

                    if rec_texts:

                        for index, text in enumerate(
                            rec_texts
                        ):

                            if not text:
                                continue

                            text = self._clean_text(
                                text
                            )

                            if not text:
                                continue

                            texts.append(text)

                            if index < len(rec_scores):

                                scores.append(
                                    float(
                                        rec_scores[index]
                                    )
                                )

                            else:

                                scores.append(
                                    0.0
                                )

                # ------------------------------------------
                # PaddleOCR result object
                # ------------------------------------------

                else:

                    data = getattr(
                        item,
                        "json",
                        None
                    )

                    if callable(data):

                        data = data()

                    if isinstance(data, dict):

                        rec_texts = data.get(
                            "rec_texts",
                            []
                        )

                        rec_scores = data.get(
                            "rec_scores",
                            []
                        )

                        for index, text in enumerate(
                            rec_texts
                        ):

                            if not text:
                                continue

                            text = self._clean_text(
                                text
                            )

                            if not text:
                                continue

                            texts.append(text)

                            if index < len(rec_scores):

                                scores.append(
                                    float(
                                        rec_scores[index]
                                    )
                                )

                            else:

                                scores.append(
                                    0.0
                                )

        except Exception as error:

            print(
                f"OCR parsing warning: {error}"
            )

            return None

        # --------------------------------------------------
        # Nothing detected
        # --------------------------------------------------

        if not texts:
            return None

        # --------------------------------------------------
        # Select best result
        # --------------------------------------------------

        if scores and len(scores) == len(texts):

            best_index = max(
                range(len(scores)),
                key=lambda index: scores[index]
            )

            return texts[best_index]

        return texts[0]

    # ======================================================
    # Clean Plate Text
    # ======================================================

    @staticmethod
    def _clean_text(text):

        if text is None:
            return None

        text = str(text)

        # Remove spaces and line breaks

        text = text.replace(
            " ",
            ""
        )

        text = text.replace(
            "\n",
            ""
        )

        text = text.replace(
            "\r",
            ""
        )

        # Keep only alphanumeric characters

        text = "".join(
            character
            for character in text
            if character.isalnum()
        )

        # Pakistan plate normalization / validation
        try:
            from app.services.plate_validator import postprocess_ocr_plate
            pk = postprocess_ocr_plate(text)
            if pk:
                return pk
        except Exception:
            pass

        if not text:
            return None

        return text.upper()