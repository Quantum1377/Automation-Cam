"""
Gestos básicos por heurística (Fase 1).

Fase 2: substituir ou complementar com classificador por IA.
Fase 3: gestos podem ser combinados com comandos de voz.
"""

from __future__ import annotations

import math

import config

# Nomes dos gestos reconhecidos
INDEX_POINTING = "INDEX_POINTING"
PINCH = "PINCH"
NONE = "NONE"

# Índices MediaPipe Hand Landmarks
_WRIST = 0
_THUMB_TIP = 4
_INDEX_TIP = 8
_INDEX_PIP = 6
_MIDDLE_TIP = 12
_MIDDLE_PIP = 10
_RING_TIP = 16
_RING_PIP = 14
_PINKY_TIP = 20
_PINKY_PIP = 18


def _distance(a: tuple[float, float, float], b: tuple[float, float, float]) -> float:
    return math.hypot(a[0] - b[0], a[1] - b[1])


def _finger_extended(
    landmarks: list[tuple[float, float, float]],
    tip: int,
    pip: int,
) -> bool:
    """Dedo estendido se a ponta estiver acima (menor y) da articulação PIP."""
    return landmarks[tip][1] < landmarks[pip][1]


def detect_gesture(landmarks: list[tuple[float, float, float]] | None) -> str:
    """
    Identifica o gesto da mão a partir dos 21 landmarks.

    Args:
        landmarks: Lista de 21 pontos (x, y, z) normalizados, ou None.

    Returns:
        Nome do gesto (constantes do módulo) ou NONE.
    """
    if not landmarks or len(landmarks) < 21:
        return NONE

    index_on = _finger_extended(landmarks, _INDEX_TIP, _INDEX_PIP)
    middle_on = _finger_extended(landmarks, _MIDDLE_TIP, _MIDDLE_PIP)
    ring_on = _finger_extended(landmarks, _RING_TIP, _RING_PIP)
    pinky_on = _finger_extended(landmarks, _PINKY_TIP, _PINKY_PIP)

    pinch_dist = _distance(landmarks[_THUMB_TIP], landmarks[_INDEX_TIP])
    if pinch_dist < config.PINCH_DISTANCE_THRESHOLD:
        return PINCH

    if index_on and not middle_on and not ring_on and not pinky_on:
        return INDEX_POINTING

    return NONE
