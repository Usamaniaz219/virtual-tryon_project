# Virtual Try-On AI Application

A full-stack AI application that allows users to virtually try on clothes using their own photos. It leverages a custom ComfyUI workflow (GroundingDino + SAM) to intelligently segment and overlay clothing items onto a person's image.

## Architecture

- **Frontend**: Next.js 14 (App Router) + Tailwind CSS
- **Backend**: FastAPI (Python)
- **AI Engine**: ComfyUI (running locally)

## Prerequisites

- **ComfyUI**: Must be running on `http://127.0.0.1:8188`.
- **Node.js**: v18+ installed.
- **Python**: v3.10+ installed.

## 🚀 How to Run

### 1. Start the Backend

The backend handles image uploads and communicates with ComfyUI.

```powershell
# In the root directory
uvicorn comfy_api.main:app --port 8000
```
*The API will be available at `http://localhost:8000` (Docs: `/docs`).*

### 2. Start the Frontend

The frontend provides the user interface.

```powershell
# Open a new terminal
cd frontend
npm run dev
```
*The UI will be available at `http://localhost:3000`.*

## Usage

1. Open [http://localhost:3000](http://localhost:3000).
2. Upload a **Person Image** (target).
3. Upload a **Clothing Image** (source).
4. Click **Generate Try-On**.
5. View the result, preview in fullscreen, or download the image.
