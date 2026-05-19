"""
Controle de mouse e teclado via PyAutoGUI.

Mapeia coordenadas normalizadas da mão para a resolução da tela.
"""

from __future__ import annotations

import pyautogui

import config

pyautogui.FAILSAFE = config.PYAUTOGUI_FAILSAFE


class InputController:
    """Executa ações de mouse e teclado no sistema."""

    def __init__(
        self,
        screen_width: int | None = None,
        screen_height: int | None = None,
    ) -> None:
        self.screen_width = screen_width or config.SCREEN_WIDTH
        self.screen_height = screen_height or config.SCREEN_HEIGHT
        self._last_norm: tuple[float, float] | None = None

    def landmark_to_screen(self, x: float, y: float) -> tuple[int, int]:
        """
        Converte coordenadas normalizadas do landmark para pixels da tela.

        Args:
            x, y: Valores entre 0 e 1 (origem canto superior esquerdo do frame).

        Returns:
            Tupla (pixel_x, pixel_y).
        """
        px = int(x * self.screen_width)
        py = int(y * self.screen_height)
        return px, py

    def reset_mouse_tracking(self) -> None:
        """Zera o ponto de referência do modo relativo."""
        self._last_norm = None

    def move_mouse(self, x: float, y: float) -> None:
        """
        Move o cursor a partir de coordenadas normalizadas (0–1) da câmera.

        Modo relativo: desloca o mouse conforme o movimento da mão × sensibilidade.
        Modo absoluto: mapeia posição na câmera para a tela com ganho.
        """
        if config.MOUSE_USE_RELATIVE:
            if self._last_norm is None:
                self._last_norm = (x, y)
                return
            dx = (x - self._last_norm[0]) * config.MOUSE_SENSITIVITY
            dy = (y - self._last_norm[1]) * config.MOUSE_SENSITIVITY
            self._last_norm = (x, y)
            px = int(dx * self.screen_width)
            py = int(dy * self.screen_height)
            if px != 0 or py != 0:
                pyautogui.moveRel(px, py)
            return

        cx = 0.5 + (x - 0.5) * config.MOUSE_SENSITIVITY
        cy = 0.5 + (y - 0.5) * config.MOUSE_SENSITIVITY
        cx = max(0.0, min(1.0, cx))
        cy = max(0.0, min(1.0, cy))
        px, py = self.landmark_to_screen(cx, cy)
        pyautogui.moveTo(px, py)

    def click(self, button: str = "left") -> None:
        """
        Clica com o botão indicado.

        Args:
            button: 'left', 'right' ou 'middle'.
        """
        pyautogui.click(button=button)

    def scroll(self, direction: int) -> None:
        """
        Rola a roda do mouse.

        Args:
            direction: Positivo = cima, negativo = baixo (unidades PyAutoGUI).
        """
        pyautogui.scroll(direction)

    def press_key(self, key: str) -> None:
        """
        Pressiona uma tecla.

        Args:
            key: Nome da tecla aceito pelo PyAutoGUI (ex.: 'esc', 'enter').
        """
        pyautogui.press(key)
