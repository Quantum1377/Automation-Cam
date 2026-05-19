"""
HandControl — loop principal.

Captura frame → detecta mãos → reconhece gesto → executa ação.
ESC ou X na janela para sair.
"""

from __future__ import annotations

import sys

import cv2
import numpy as np
import pyautogui

import config
from core.camera import Camera
from core.controller import InputController
from core.detector import DetectedHand, HandDetector
from gestures import basic_gestures as gestures
from utils.smoother import CoordinateSmoother

_INDEX_TIP = 8
_WINDOW_NAME = "HandControl"


def _apply_mouse(
    gesture: str,
    landmarks: list[tuple[float, float, float]],
    controller: InputController,
    smoother: CoordinateSmoother,
) -> None:
    if gesture == gestures.INDEX_POINTING:
        x, y = landmarks[_INDEX_TIP][0], landmarks[_INDEX_TIP][1]
        sx, sy = smoother.update(x, y)
        controller.move_mouse(sx, sy)
    else:
        smoother.reset()
        controller.reset_mouse_tracking()


def _apply_click(gesture: str, prev_gesture: str, controller: InputController) -> None:
    if gesture != prev_gesture and gesture == gestures.PINCH:
        controller.click("left")


def _process_hands(
    hands: list[DetectedHand],
    controller: InputController,
    smoother: CoordinateSmoother,
    prev_gestures: dict[str, str],
) -> str:
    """
    Processa cada mão em paralelo no mesmo frame.

    Apenas MOUSE_HAND pode usar INDEX_POINTING (cursor).
    A outra mão (CLICK_HAND) pode pinçar ao mesmo tempo, sem interferir no mouse.
    """
    if not hands:
        smoother.reset()
        controller.reset_mouse_tracking()
        return "Gesto: NONE"

    labels: list[str] = []
    pointer_hand_seen = False

    for hand in hands:
        gesture = gestures.detect_gesture(hand.landmarks)
        prev = prev_gestures.get(hand.handedness, gestures.NONE)
        is_pointer = hand.handedness == config.MOUSE_HAND

        if is_pointer:
            pointer_hand_seen = True
            _apply_mouse(gesture, hand.landmarks, controller, smoother)
            _apply_click(gesture, prev, controller)
            labels.append(f"{hand.handedness}: {gesture} [cursor]")
        else:
            # Mão secundária: pinça em paralelo; INDEX_POINTING não move o mouse
            _apply_click(gesture, prev, controller)
            if gesture == gestures.INDEX_POINTING:
                labels.append(f"{hand.handedness}: {gesture} [só {config.MOUSE_HAND} move]")
            else:
                labels.append(f"{hand.handedness}: {gesture} [clique]")

        prev_gestures[hand.handedness] = gesture

    if not pointer_hand_seen:
        smoother.reset()
        controller.reset_mouse_tracking()

    return " | ".join(labels)


def _user_requested_exit(*, frames_shown: int) -> bool:
    if (cv2.waitKey(1) & 0xFF) == 27:
        return True
    if not config.DEBUG_MODE or frames_shown < 3:
        return False
    try:
        visible = cv2.getWindowProperty(_WINDOW_NAME, cv2.WND_PROP_VISIBLE)
    except cv2.error:
        return False
    return visible == 0


def main() -> int:
    camera = Camera()
    if not camera.open():
        print("Erro: não foi possível abrir a câmera. Ajuste CAMERA_INDEX em config.py.")
        return 1

    detector = HandDetector()
    controller = InputController()
    smoother = CoordinateSmoother()

    if config.DEBUG_MODE:
        cv2.namedWindow(_WINDOW_NAME, cv2.WINDOW_NORMAL)

    print("HandControl ativo. ESC ou X na janela para sair.")
    print(
        f"Cursor: só mão {config.MOUSE_HAND} (INDEX_POINTING) | "
        f"Pinça em paralelo: {config.CLICK_HAND} (e na mão do cursor)"
    )

    prev_gestures: dict[str, str] = {
        "Left": gestures.NONE,
        "Right": gestures.NONE,
        "Unknown": gestures.NONE,
    }
    frames_shown = 0

    try:
        while True:
            ok, frame = camera.read()
            if not ok or frame is None:
                if config.CAMERA_RECONNECT:
                    camera.reconnect()
                if config.DEBUG_MODE:
                    blank = np.zeros(
                        (config.FRAME_HEIGHT, config.FRAME_WIDTH, 3), dtype=np.uint8
                    )
                    cv2.putText(
                        blank, "Camera: reconectando...", (10, 30),
                        cv2.FONT_HERSHEY_SIMPLEX, 0.7, (0, 165, 255), 2,
                    )
                    cv2.imshow(_WINDOW_NAME, blank)
                    frames_shown += 1
                if _user_requested_exit(frames_shown=frames_shown):
                    break
                continue

            hands = detector.process(frame)
            gesture_text = _process_hands(
                hands, controller, smoother, prev_gestures
            )

            if not hands:
                prev_gestures["Left"] = gestures.NONE
                prev_gestures["Right"] = gestures.NONE

            if config.DEBUG_MODE:
                frame = detector.draw(frame)
                cv2.putText(
                    frame, gesture_text, (10, 30),
                    cv2.FONT_HERSHEY_SIMPLEX, 0.5, (0, 255, 0), 2,
                )
                cv2.imshow(_WINDOW_NAME, frame)
                frames_shown += 1

            if _user_requested_exit(frames_shown=frames_shown):
                break
    finally:
        camera.release()
        detector.close()
        cv2.destroyAllWindows()

    return 0


if __name__ == "__main__":
    sys.exit(main())
