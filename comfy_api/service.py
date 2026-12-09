
import json
import uuid
import websocket
import urllib.request
import urllib.parse
import requests # efficient for multipart upload
from .config import COMFYUI_URL

def queue_prompt(prompt_workflow):
    p = {"prompt": prompt_workflow, "client_id": str(uuid.uuid4())}
    data = json.dumps(p).encode('utf-8')
    req = urllib.request.Request(f"{COMFYUI_URL}/prompt", data=data)
    return json.loads(urllib.request.urlopen(req).read())

def upload_image(file_path, image_type="input", overwrite=False):
    with open(file_path, "rb") as f:
        files = {"image": f}
        data = {
            "type": image_type, 
            "overwrite": str(overwrite).lower()
        }
        response = requests.post(f"{COMFYUI_URL}/upload/image", files=files, data=data)
        return response.json()

def upload_image_bytes(file_bytes, filename, image_type="input", overwrite=False):
    files = {"image": (filename, file_bytes)}
    data = {
        "type": image_type, 
        "overwrite": str(overwrite).lower()
    }
    response = requests.post(f"{COMFYUI_URL}/upload/image", files=files, data=data)
    response.raise_for_status()
    return response.json()

def comfy_image_ref(upload_result):
    """Turn ComfyUI's upload response into the value LoadImage expects."""
    name = upload_result["name"]
    subfolder = upload_result.get("subfolder") or ""
    return f"{subfolder}/{name}" if subfolder else name

def get_image(filename, subfolder, folder_type):
    data = {"filename": filename, "subfolder": subfolder, "type": folder_type}
    url_values = urllib.parse.urlencode(data)
    with urllib.request.urlopen(f"{COMFYUI_URL}/view?{url_values}") as response:
        return response.read()

def get_history(prompt_id):
    with urllib.request.urlopen(f"{COMFYUI_URL}/history/{prompt_id}") as response:
        return json.loads(response.read())

def track_progress(prompt, client_id, ws):
    prompt_id = queue_prompt(prompt)['prompt_id']
    while True:
        out = ws.recv()
        if isinstance(out, str):
            message = json.loads(out)
            if message['type'] == 'executing':
                data = message['data']
                if data['node'] is None and data['prompt_id'] == prompt_id:
                    break # execution done
    return prompt_id

