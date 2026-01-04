
import urllib.request
import json
import sys

def get_history():
    url = "http://127.0.0.1:8188/history"
    try:
        with urllib.request.urlopen(url) as response:
            if response.status != 200:
                print(f"Error: Status {response.status}")
                return
            data = json.loads(response.read().decode('utf-8'))
            
            # Save the raw history to inspect
            with open("comfy_history.json", "w") as f:
                json.dump(data, f, indent=2)
                
            print(f"Successfully fetched history. Found {len(data)} entries.")
            
            if not data:
                print("History is empty. Please run the workflow once in ComfyUI so I can capture it.")
                return

            # Get the last item
            last_key = list(data.keys())[-1]
            last_entry = data[last_key]
            
            # The workflow structure used for execution is usually in 'prompt' (which is the input prompt)
            # wait, history endpoint returns outputs. 
            # We want the input prompt structure to know the nodes.
            # Usually ComfyUI history has: { prompt_id: { "prompt": [array... structure], "outputs": ..., "status": ... } }
            # Actually, let's verify the structure.
            
            print(f"Last job ID: {last_key}")
            
    except Exception as e:
        print(f"Failed to fetch history: {e}")

if __name__ == "__main__":
    get_history()
