"""
Captura de vídeo via OpenCV (webcam ou DroidCam).
"""

from __future__ import annotations

from typing import Any

import cv2

import config


class Camera:
    """Abre e lê frames da câmera (OpenCV VideoCapture)."""

    def __init__(
        self,
        index: int | None = None,
        url: str | None = None,
        width: int | None = None,
        height: int | None = None,
    ) -> None:
        self._index = index if index is not None else config.CAMERA_INDEX
        self._url = url if url is not None else config.DROIDCAM_URL
        self._width = width or config.FRAME_WIDTH
        self._height = height or config.FRAME_HEIGHT
        self._cap: cv2.VideoCapture | None = None

    def open(self) -> bool:
        """Abre a conexão com a câmera. Retorna True se bem-sucedido."""
        source = self._url if self._url else self._index
        self._cap = cv2.VideoCapture(source)

        if not self._cap.isOpened():
            return False

        self._cap.set(cv2.CAP_PROP_FRAME_WIDTH, self._width)
        self._cap.set(cv2.CAP_PROP_FRAME_HEIGHT, self._height)
        return True

    def read(self) -> tuple[bool, Any]:
        """Lê o próximo frame (sucesso, frame BGR ou None)."""
        if self._cap is None:
            return False, None
        return self._cap.read()

    def reconnect(self) -> bool:
        """Fecha e reabre a câmera."""
        self.release()
        return self.open()

    def release(self) -> None:
        """Libera o recurso da câmera."""
        if self._cap is not None:
            self._cap.release()
            self._cap = None
