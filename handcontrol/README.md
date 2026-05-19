# HandControl

Controle do computador por gestos das mãos usando webcam do PC ou câmera do celular (DroidCam), OpenCV e MediaPipe.

## Visão geral

O HandControl captura vídeo em tempo real, detecta 21 pontos da mão com **MediaPipe Hand Landmarker** (API Tasks) e mapeia gestos simples para ações de mouse e teclado via PyAutoGUI.

### Roadmap

| Fase | Descrição | Status |
|------|-----------|--------|
| 1 | Gestos heurísticos (`gestures/basic_gestures.py`) | **Atual** |
| 2 | Reconhecimento de gestos por IA | Planejado |
| 3 | Comandos de voz | Planejado |

## Requisitos

- Python 3.10+
- Webcam USB integrada **ou** [DroidCam](https://www.dev47apps.com/) (opcional)
- Windows, macOS ou Linux

## Instalação

```bash
cd handcontrol
python -m venv .venv

# Windows
.venv\Scripts\activate

# Linux/macOS
source .venv/bin/activate

pip install -r requirements.txt
```

Na primeira execução, o modelo `hand_landmarker.task` (~3 MB) é baixado automaticamente para `models/`.

> **MediaPipe:** versões `>= 0.10.31` removeram `mp.solutions`. Use `mediapipe>=0.10.30` conforme o `requirements.txt`. Em Python 3.13, apenas essas versões estão disponíveis no PyPI.

## Configuração

Edite `config.py`:

| Variável | Descrição |
|----------|-----------|
| `CAMERA_INDEX` | Índice da câmera USB (ex.: `0`) |
| `DROIDCAM_URL` | URL HTTP do DroidCam Wi-Fi (ex.: `http://192.168.0.10:4747/video`) |
| `SCREEN_WIDTH` / `SCREEN_HEIGHT` | Resolução do monitor |
| `SMOOTHING_FACTOR` | Suavização do cursor (menor = mais rápido, ex. `2`) |
| `MOUSE_SENSITIVITY` | Ganho do movimento (ex. `2.5`; suba para mais rápido) |
| `MOUSE_USE_RELATIVE` | `True` = movimento relativo (recomendado) |
| `DETECTION_CONFIDENCE` | Limiar mínimo de confiança do MediaPipe |
| `HAND_LANDMARKER_MODEL` | Caminho do arquivo `.task` do Hand Landmarker |
| `MAX_NUM_HANDS` | Máximo de mãos detectadas (`2`) |
| `MOUSE_HAND` / `CLICK_HAND` | Com 2 mãos: `"Right"` move mouse, `"Left"` clica |
| `DEBUG_MODE` | Exibir janela com landmarks |

Use **ou** `CAMERA_INDEX` **ou** `DROIDCAM_URL`, não os dois ao mesmo tempo.

## Testar sem DroidCam (webcam do PC)

Com os valores padrão já funciona:

```python
CAMERA_INDEX = 0
DROIDCAM_URL = None
```

1. Conceda permissão de câmera ao terminal/IDE, se o Windows pedir.
2. Execute `python main.py`.
3. Se a imagem não abrir, tente `CAMERA_INDEX = 1` ou feche apps que usam a webcam.

Nenhum app extra é necessário — o OpenCV usa a mesma API que Zoom, OBS, etc.

## Conectar o DroidCam

### USB

1. Instale o DroidCam no PC e no celular.
2. Conecte por cabo e abra o app no modo USB.
3. Deixe `DROIDCAM_URL = None` e ajuste `CAMERA_INDEX` (geralmente `0` ou `1`).

### Wi-Fi

1. Conecte PC e celular na mesma rede.
2. No DroidCam, anote o IP e a porta (padrão `4747`).
3. Em `config.py`, defina por exemplo:
   ```python
   DROIDCAM_URL = "http://192.168.0.10:4747/video"
   ```

## Executar

```bash
python main.py
```

Pressione **ESC** ou feche a janela (**X**) para encerrar.

> **Nota:** PyAutoGUI move o mouse de verdade. Teste em ambiente seguro; o canto superior esquerdo da tela ativa o failsafe (interrompe o PyAutoGUI).

## Tabela de gestos

| Gesto | Descrição | Ação |
|-------|-----------|------|
| **INDEX_POINTING** | Só o indicador levantado | Mover o mouse |
| **PINCH** | Polegar + indicador próximos | Clique esquerdo |

Com **duas mãos** (verde = direita, laranja = esquerda), **ao mesmo tempo**:

- Só **`MOUSE_HAND`** (padrão direita): **INDEX_POINTING** move o cursor
- **Outra mão**: pinça clica em paralelo, sem travar o mouse
- A mão do cursor também pode pinçar

Com **uma mão** visível: só ela controla o cursor se for a `MOUSE_HAND`; senão só pinça.

Ajuste `MOUSE_HAND` em `config.py` se estiver invertido na câmera.

## Estrutura do projeto

```
handcontrol/
├── main.py
├── config.py
├── requirements.txt
├── core/           # câmera, detecção, input
├── gestures/       # Fase 1 — regras; Fase 2 — IA aqui
└── utils/          # suavização e helpers futuros
```

## Licença

Uso do repositório conforme definido pelo autor do projeto.
