"""
Suavização de coordenadas com média móvel.

Reduz tremor da mão no movimento do cursor.
"""

from __future__ import annotations

from collections import deque

import config


class CoordinateSmoother:
    """Média móvel para pares (x, y) normalizados."""

    def __init__(self, window_size: int | None = None) -> None:
        """
        Args:
            window_size: Tamanho da janela; usa config.SMOOTHING_FACTOR se omitido.
        """
        size = window_size or config.SMOOTHING_FACTOR
        self._window_size = max(1, size)
        self._xs: deque[float] = deque(maxlen=self._window_size)
        self._ys: deque[float] = deque(maxlen=self._window_size)

    def update(self, x: float, y: float) -> tuple[float, float]:
        """
        Adiciona um ponto e retorna a média suavizada.

        Args:
            x, y: Coordenadas normalizadas.

        Returns:
            Tupla (x_suavizado, y_suavizado).
        """
        self._xs.append(x)
        self._ys.append(y)
        sx = sum(self._xs) / len(self._xs)
        sy = sum(self._ys) / len(self._ys)
        return sx, sy

    def reset(self) -> None:
        """Limpa o histórico (ex.: ao trocar de gesto ou perder a mão)."""
        self._xs.clear()
        self._ys.clear()
