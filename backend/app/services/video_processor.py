import cv2
import shutil
import subprocess

from uuid import uuid4
from pathlib import Path

from app.config import OUTPUT_FOLDER


class VideoProcessor:

    def __init__(self, video_path):

        self.video_path = video_path

        self.cap = cv2.VideoCapture(
            video_path
        )

        if not self.cap.isOpened():
            raise Exception(
                "Unable to open video."
            )

        # --------------------------------------------------
        # Video Information
        # --------------------------------------------------

        self.width = int(
            self.cap.get(
                cv2.CAP_PROP_FRAME_WIDTH
            )
        )

        self.height = int(
            self.cap.get(
                cv2.CAP_PROP_FRAME_HEIGHT
            )
        )

        self.fps = self.cap.get(
            cv2.CAP_PROP_FPS
        )

        if self.fps <= 0:
            self.fps = 25.0

        # --------------------------------------------------
        # Final Output
        # --------------------------------------------------

        self.output_path = (
            OUTPUT_FOLDER /
            f"{uuid4().hex}.mp4"
        )

        # --------------------------------------------------
        # Temporary OpenCV Output
        # --------------------------------------------------

        self.temp_output_path = (
            OUTPUT_FOLDER /
            f"{uuid4().hex}_temp.mp4"
        )

        # --------------------------------------------------
        # OpenCV Writer
        # --------------------------------------------------

        self.writer = cv2.VideoWriter(
            str(self.temp_output_path),
            cv2.VideoWriter_fourcc(
                *"mp4v"
            ),
            self.fps,
            (
                self.width,
                self.height
            )
        )

        if not self.writer.isOpened():

            self.cap.release()

            raise Exception(
                "Unable to create video writer."
            )

    # ======================================================
    # Read Frame
    # ======================================================

    def read(self):

        return self.cap.read()

    # ======================================================
    # Write Frame
    # ======================================================

    def write(self, frame):

        if frame is None:
            return

        self.writer.write(
            frame
        )

    # ======================================================
    # Release + Convert
    # ======================================================

    def release(self):

        self.cap.release()

        self.writer.release()

        # --------------------------------------------------
        # Convert temporary video to H.264
        # --------------------------------------------------

        self._convert_to_browser_format()

    # ======================================================
    # FFmpeg Conversion
    # ======================================================

    def _convert_to_browser_format(self):

        ffmpeg_path = shutil.which(
            "ffmpeg"
        )

        # --------------------------------------------------
        # FFmpeg unavailable
        # --------------------------------------------------

        if ffmpeg_path is None:

            print(
                "WARNING: FFmpeg not found."
            )

            print(
                "Using OpenCV MP4 output instead."
            )

            try:

                if self.output_path.exists():
                    self.output_path.unlink()

                Path(
                    self.temp_output_path
                ).replace(
                    self.output_path
                )

            except Exception as error:

                raise Exception(
                    f"Unable to finalize video: {error}"
                )

            return

        # --------------------------------------------------
        # FFmpeg command
        # --------------------------------------------------

        command = [

            ffmpeg_path,

            "-y",

            "-i",
            str(
                self.temp_output_path
            ),

            # Video codec
            "-c:v",
            "libx264",

            # Browser-compatible pixel format
            "-pix_fmt",
            "yuv420p",

            # Fast browser playback
            "-movflags",
            "+faststart",

            # No audio because OpenCV output
            # does not contain audio
            "-an",

            str(
                self.output_path
            ),
        ]

        try:

            result = subprocess.run(
                command,
                stdout=subprocess.PIPE,
                stderr=subprocess.PIPE,
                text=True,
                check=False,
            )

            if result.returncode != 0:

                print(
                    "FFmpeg conversion failed."
                )

                print(
                    result.stderr
                )

                # --------------------------------------------------
                # Fallback to OpenCV-generated video
                # --------------------------------------------------

                if self.output_path.exists():
                    self.output_path.unlink()

                Path(
                    self.temp_output_path
                ).replace(
                    self.output_path
                )

                return

        finally:

            # --------------------------------------------------
            # Delete temporary file
            # --------------------------------------------------

            if self.temp_output_path.exists():

                try:

                    self.temp_output_path.unlink()

                except Exception:
                    pass