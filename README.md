# Virtual Try-On

[![CI](https://github.com/Usamaniaz219/virtual-tryon_project/actions/workflows/ci.yml/badge.svg)](https://github.com/Usamaniaz219/virtual-tryon_project/actions/workflows/ci.yml)
[![Python 3.10+](https://img.shields.io/badge/python-3.10%2B-3776AB?logo=python&logoColor=white)](https://www.python.org/)
[![FastAPI](https://img.shields.io/badge/FastAPI-009688?logo=fastapi&logoColor=white)](https://fastapi.tiangolo.com/)
[![Next.js](https://img.shields.io/badge/Next.js-16-000000?logo=nextdotjs&logoColor=white)](https://nextjs.org/)
[![ComfyUI](https://img.shields.io/badge/ComfyUI-workflow-4B32C3)](https://github.com/comfyanonymous/ComfyUI)
[![License: MIT](https://img.shields.io/badge/license-MIT-green.svg)](LICENSE)

A full-stack app that swaps a garment in a person photo. Describe what to replace ("shirt", "pants", "dress"), and the app finds that garment with **GroundingDINO**, cuts out its exact shape with **Segment Anything (SAM)**, and fills that region with the new clothing image, all inside a **ComfyUI** workflow.

## How it works

```mermaid
flowchart TD
    UI[Next.js UI] -->|person, garment, prompt| API[FastAPI<br/>POST /generate]
    API -->|upload images, queue workflow| C

    subgraph C[ComfyUI workflow]
        direction TB
        P[Person photo] --> G[GroundingDINO<br/>find the prompt] --> S[SAM<br/>exact garment mask]
        S --> M[Mask]
        P --> X[Composite]
        GI[Garment image] --> X
        M --> X
    end

    X -->|result PNG| API --> UI
```

1. The UI sends the person photo, the garment image and a text prompt to the backend.
2. The backend uploads both images to ComfyUI, fills them and the prompt into `comfy_api/workflow_template.json`, queues the workflow, and waits for it to finish over ComfyUI's WebSocket.
3. In ComfyUI, GroundingDINO finds the region matching the prompt in the person photo, and SAM turns it into a pixel-accurate mask.
4. The garment image is composited onto the person photo through that mask, and the result comes back to the UI as a PNG.

**What this is and isn't:** this is segmentation-guided compositing, not a generative try-on model. The garment image is pasted as is, at the same position; it isn't warped to the person's pose or body shape. It works best when the person photo and the garment image are the same size and the garment is roughly where the person's clothing is, as in paired try-on datasets.

## Tech stack

| Part | Tools |
| --- | --- |
| Frontend | Next.js 16 (App Router), React 19, Tailwind CSS 4, axios |
| Backend | FastAPI, Uvicorn, `websocket-client`, `requests` |
| AI pipeline | ComfyUI, GroundingDINO (SwinT OGC), SAM (ViT-H) |

## Project structure

```
├── comfy_api/
│   ├── main.py                 # FastAPI app: GET /, POST /generate
│   ├── service.py              # ComfyUI HTTP helpers (upload, history, view)
│   ├── workflow_manager.py     # Loads the template and fills in images and prompt
│   ├── workflow_template.json  # ComfyUI workflow in API format
│   └── config.py               # ComfyUI URL
├── frontend/                   # Next.js UI
├── scripts/smoke_test.py       # Sends two images to the backend and saves the result
├── tests/                      # Pytest suite with ComfyUI mocked
└── requirements.txt
```

## Getting started

### Prerequisites

- Python 3.10+ and Node.js 20.9+ (required by Next.js 16)
- [ComfyUI](https://github.com/comfyanonymous/ComfyUI). A GPU is strongly recommended, since SAM ViT-H is large.

### 1. Set up ComfyUI

Install these custom node packs, for example with [ComfyUI-Manager](https://github.com/ltdrdata/ComfyUI-Manager):

| Node pack | Provides |
| --- | --- |
| [comfyui_segment_anything](https://github.com/storyicon/comfyui_segment_anything) | `SAMModelLoader`, `GroundingDinoModelLoader`, `GroundingDinoSAMSegment` |
| [ComfyUI_essentials](https://github.com/cubiq/ComfyUI_essentials) | `ImageComposite+` |

The workflow uses the `sam_vit_h` (2.56 GB) and `GroundingDINO_SwinT_OGC` (694 MB) models. The segment-anything node pack downloads them on first run.

Start ComfyUI on its default address, http://127.0.0.1:8188. To use a different address, change `COMFYUI_URL` in `comfy_api/config.py`.

### 2. Start the backend

```bash
pip install -r requirements.txt
uvicorn comfy_api.main:app --port 8000
```

### 3. Start the frontend

```bash
cd frontend
npm install
npm run dev
```

Open http://localhost:3000, upload a **person image** and a **clothing item**, adjust the prompt if needed, and click **Generate Try-On**.

## API

### `POST /generate`

`multipart/form-data` fields:

| Field | Type | Description | Default |
| --- | --- | --- | --- |
| `image1` | file | Person photo | required |
| `image2` | file | Garment image | required |
| `prompt` | text | What to replace in the person photo | `shirt` |
| `threshold` | number | GroundingDINO detection threshold | `0.3` |

On success it returns the result as `image/png`. On failure it returns status `500` with `{"error": "…"}`; the full error is logged on the server.

```bash
curl -X POST http://localhost:8000/generate \
  -F image1=@person.jpg -F image2=@garment.jpg -F prompt=shirt \
  -o result.png
```

Or use the script:

```bash
python scripts/smoke_test.py person.jpg garment.jpg --prompt shirt --out result.png
```

### `GET /`

Health check: `{"status": "ComfyUI Wrapper running"}`.

## Tests

```bash
pip install pytest httpx
pytest -q
```

The tests mock ComfyUI, so they run without it, a GPU or any models. They check that the workflow receives the filenames ComfyUI actually stored the uploads under, and that errors come back as short JSON messages.

## Limitations and next steps

- The garment isn't warped to the body. A pose-aware or diffusion-based try-on model (for example IDM-VTON or OOTDiffusion in ComfyUI) would handle arbitrary photos.
- The frontend's backend URL (`http://localhost:8000`) is hard-coded in `frontend/src/app/page.tsx`.

## License

Released under the [MIT License](LICENSE). GroundingDINO, SAM and the ComfyUI node packs have their own licenses.
