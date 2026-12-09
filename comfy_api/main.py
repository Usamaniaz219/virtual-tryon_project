
from fastapi import FastAPI, UploadFile, File, Form
from fastapi.responses import JSONResponse, Response
import logging
import uuid
import websocket
import json
import threading
import time
from .service import upload_image_bytes, comfy_image_ref, get_image, get_history, queue_prompt
from .config import COMFYUI_URL
from .workflow_manager import load_workflow, update_workflow

logger = logging.getLogger("comfy_api")

app = FastAPI(title="Virtual Try-On API")

from fastapi.middleware.cors import CORSMiddleware

app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:3000"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# WebSocket client needs to be persistent/connected per request or global? 
# For simplicity, we connect per request or just rely on polling history if WS is flaky. 
# But WS is better for real-time waiting.
# Let's simple queue and poll history for simplicity and robustness in HTTP context, 
# or use a blocking call with WS.

def execute_workflow(image1_bytes, image1_name, image2_bytes, image2_name, prompt_text, threshold):
    # 1. Upload Images. ComfyUI may store an upload under a different name
    # (e.g. "photo (1).png" when "photo.png" already exists with other
    # content), so the workflow must use the name ComfyUI returns.
    stored_image1 = comfy_image_ref(upload_image_bytes(image1_bytes, image1_name))
    stored_image2 = comfy_image_ref(upload_image_bytes(image2_bytes, image2_name))
    
    # 2. Prepare Workflow
    workflow = load_workflow()
    workflow = update_workflow(workflow, stored_image1, stored_image2, prompt_text, threshold)
    
    # 3. Queue Workflow
    client_id = str(uuid.uuid4())
    ws = websocket.WebSocket()
    ws.connect(f"{COMFYUI_URL.replace('http', 'ws')}/ws?clientId={client_id}")
    
    # Send execution request
    p = {"prompt": workflow, "client_id": client_id}
    data = json.dumps(p).encode('utf-8')
    import urllib.request
    req = urllib.request.Request(f"{COMFYUI_URL}/prompt", data=data)
    prompt_res = json.loads(urllib.request.urlopen(req).read())
    prompt_id = prompt_res['prompt_id']
    
    # 4. Wait for completion via WebSocket
    while True:
        out = ws.recv()
        if isinstance(out, str):
            message = json.loads(out)
            # print(message) # debug
            if message['type'] == 'executing':
                data = message['data']
                if data['node'] is None and data['prompt_id'] == prompt_id:
                    break # execution done
    
    ws.close()
    
    # 5. Get History for Outputs
    history = get_history(prompt_id)
    history_data = history[prompt_id]
    outputs = history_data['outputs']
    
    # Find SaveImage node output (Node 9 in extracted template)
    # Priority: Node 9 > Any other SaveImage/PreviewImage
    target_node_id = "9"
    images_output = []
    
    if target_node_id in outputs:
        node_output = outputs[target_node_id]
        if 'images' in node_output:
            for img in node_output['images']:
                image_data = get_image(img['filename'], img['subfolder'], img['type'])
                images_output.append(image_data)
    else:
        # Fallback if Node 9 didn't run or wasn't found (shouldn't happen if workflow is consistent)
        for node_id, node_output in outputs.items():
            if 'images' in node_output:
                for img in node_output['images']:
                    image_data = get_image(img['filename'], img['subfolder'], img['type'])
                    images_output.append(image_data)
                
    return images_output

@app.post("/generate")
async def generate(
    image1: UploadFile = File(...),
    image2: UploadFile = File(...),
    prompt: str = Form("shirt"),
    threshold: float = Form(0.3)
):
    img1_content = await image1.read()
    img2_content = await image2.read()
    
    # Unique filenames to avoid collision if run in parallel (optional)
    # But ComfyUI overwrites if same name. 
    # Use original filename for now or randomize.
    import os
    img1_name = os.path.basename(image1.filename)
    img2_name = os.path.basename(image2.filename)
    
    # Run
    try:
        results = execute_workflow(img1_content, img1_name, img2_content, img2_name, prompt, threshold)
    except Exception:
        # Log the full traceback on the server; don't send it to the client
        logger.exception("ComfyUI workflow failed")
        return JSONResponse({"error": "Image generation failed. Check that ComfyUI is running."}, status_code=500)
    
    if not results:
        return JSONResponse({"error": "No image generated"}, status_code=500)
        
    # Return first image
    return Response(content=results[0], media_type="image/png")

@app.get("/")
def read_root():
    return {"status": "ComfyUI Wrapper running"}
