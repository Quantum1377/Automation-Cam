"""
Detecção de mãos com MediaPipe Tasks (HandLandmarker).

Suporta até ``config.MAX_NUM_HANDS`` mãos simultâneas com classificação Left/Right.
"""

from __future__ import annotations

import urllib.request
from dataclasses import dataclass
from pathlib import Path
from typing import Any

import cv2
import numpy as np
from mediapipe.tasks.python import vision
from mediapipe.tasks.python.core import base_options as base_options_lib
from mediapipe.tasks.python.vision.core import image as mp_image
from mediapipe.tasks.python.vision.hand_landmarker import (
    HandLandmarkerResult,
    HandLandmarksConnections,
)

import config

_MODEL_URL = (
    "https://storage.googleapis.com/mediapipe-models/"
    "hand_landmarker/hand_landmarker/float16/1/hand_landmarker.task"
)

# Cores BGR no modo debug (uma por mão)
_HAND_COLORS: dict[str, tuple[int, int, int]] = {
    "Left": (0, 165, 255),   # laranja
    "Right": (0, 255, 0),    # verde
    "Unknown": (200, 200, 200),
}


@dataclass
class DetectedHand:
    """Uma mão detectada com landmarks e lateralidade."""

    landmarks: list[tuple[float, float, float]]
    handedness: str  # "Left", "Right" ou "Unknown"


def ensure_hand_landmarker_model(path: Path | None = None) -> Path:
    """Garante que o arquivo ``.task`` do Hand Landmarker existe localmente."""
    model_path = Path(path or config.HAND_LANDMARKER_MODEL)
    if model_path.is_file():
        return model_path

    model_path.parent.mkdir(parents=True, exist_ok=True)
    print(f"Baixando modelo Hand Landmarker para {model_path} ...")
    urllib.request.urlretrieve(_MODEL_URL, model_path)
    return model_path


class HandDetector:
    """Encapsula o HandLandmarker (MediaPipe Tasks)."""

    def __init__(
        self,
        max_hands: int | None = None,
        detection_confidence: float | None = None,
        tracking_confidence: float | None = None,
        model_path: Path | str | None = None,
    ) -> None:
        model_file = ensure_hand_landmarker_model(
            Path(model_path) if model_path else None
        )

        options = vision.HandLandmarkerOptions(
            base_options=base_options_lib.BaseOptions(
                model_asset_path=str(model_file),
            ),
            running_mode=vision.RunningMode.VIDEO,
            num_hands=max_hands or config.MAX_NUM_HANDS,
            min_hand_detection_confidence=(
                detection_confidence or config.DETECTION_CONFIDENCE
            ),
            min_tracking_confidence=tracking_confidence or config.TRACKING_CONFIDENCE,
        )
        self._landmarker = vision.HandLandmarker.create_from_options(options)
        self._last_result: HandLandmarkerResult | None = None
        self._timestamp_ms = 0

    def process(self, frame: Any) -> list[DetectedHand]:
        """
        Detecta mãos em um frame BGR.

        Returns:
            Lista de ``DetectedHand`` (0 a MAX_NUM_HANDS).
        """
        rgb = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
        if not rgb.flags["C_CONTIGUOUS"]:
            rgb = np.ascontiguousarray(rgb)

        mp_frame = mp_image.Image(
            image_format=mp_image.ImageFormat.SRGB,
            data=rgb,
        )

        self._timestamp_ms += 33
        self._last_result = self._landmarker.detect_for_video(
            mp_frame, self._timestamp_ms
        )

        detected: list[DetectedHand] = []
        if not self._last_result or not self._last_result.hand_landmarks:
            return detected

        for i, hand in enumerate(self._last_result.hand_landmarks):
            label = "Unknown"
            if self._last_result.handedness and i < len(self._last_result.handedness):
                cats = self._last_result.handedness[i]
                if cats:
                    label = cats[0].category_name

            points = [(lm.x, lm.y, lm.z) for lm in hand]
            detected.append(DetectedHand(landmarks=points, handedness=label))

        return detected

    def draw(self, frame: Any) -> Any:
        """Desenha landmarks de todas as mãos (cores por lateralidade)."""
        if not self._last_result or not self._last_result.hand_landmarks:
            return frame

        h, w, _ = frame.shape
        connections = HandLandmarksConnections.HAND_CONNECTIONS

        for i, hand in enumerate(self._last_result.hand_landmarks):
            label = "Unknown"
            if self._last_result.handedness and i < len(self._last_result.handedness):
                cats = self._last_result.handedness[i]
                if cats:
                    label = cats[0].category_name

            color = _HAND_COLORS.get(label, _HAND_COLORS["Unknown"])

            for lm in hand:
                cx, cy = int(lm.x * w), int(lm.y * h)
                cv2.circle(frame, (cx, cy), 4, color, -1)

            for conn in connections:
                j, k = conn.start, conn.end
                pt1 = (int(hand[j].x * w), int(hand[j].y * h))
                pt2 = (int(hand[k].x * w), int(hand[k].y * h))
                cv2.line(frame, pt1, pt2, color, 2)

            wrist = hand[0]
            cv2.putText(
                frame,
                label,
                (int(wrist.x * w), int(wrist.y * h) - 10),
                cv2.FONT_HERSHEY_SIMPLEX,
                0.5,
                color,
                1,
            )

        return frame

    def close(self) -> None:
        """Libera recursos do MediaPipe."""
        self._landmarker.close()
