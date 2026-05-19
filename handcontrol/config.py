"""
Configurações globais do HandControl.
"""

from pathlib import Path

_PACKAGE_DIR = Path(__file__).resolve().parent

# --- Câmera ---
CAMERA_INDEX: int = 0
DROIDCAM_URL: str | None = None  # ex.: "http://192.168.0.10:4747/video"

# --- Tela ---
SCREEN_WIDTH: int = 1920
SCREEN_HEIGHT: int = 1080

# --- Detecção (MediaPipe Tasks) ---
HAND_LANDMARKER_MODEL: Path = _PACKAGE_DIR / "models" / "hand_landmarker.task"
DETECTION_CONFIDENCE: float = 0.7
TRACKING_CONFIDENCE: float = 0.5
MAX_NUM_HANDS: int = 2

# Mão única com INDEX_POINTING (cursor). A outra mão age em paralelo (ex.: pinça).
# Valores MediaPipe: "Left" ou "Right" (vista da câmera)
MOUSE_HAND: str = "Right"
CLICK_HAND: str = "Left"  # referência no overlay; pinça funciona em ambas

# --- Cursor (INDEX_POINTING) ---
# Suavização: menor = mais rápido (1 = quase sem lag, 5 = bem suave)
SMOOTHING_FACTOR: int = 2
# Ganho do movimento (>1 = mais rápido). Relative: amplifica o deslocamento da mão.
MOUSE_SENSITIVITY: float = 2.5
# True = cursor segue o movimento da mão (recomendado). False = posição absoluta na tela.
MOUSE_USE_RELATIVE: bool = True

# --- Aplicação ---
DEBUG_MODE: bool = True
FRAME_WIDTH: int = 640
FRAME_HEIGHT: int = 480
CAMERA_RECONNECT: bool = True
PYAUTOGUI_FAILSAFE: bool = False

# --- Gestos ---
PINCH_DISTANCE_THRESHOLD: float = 0.05
