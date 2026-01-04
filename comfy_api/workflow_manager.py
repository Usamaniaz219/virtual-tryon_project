
import json
import os

WORKFLOW_FILE = os.path.join(os.path.dirname(__file__), "workflow_template.json")

def load_workflow():
    with open(WORKFLOW_FILE, "r", encoding="utf-8") as f:
        return json.load(f)

def update_workflow(workflow, image1_filename, image2_filename, prompt_text, threshold):
    # Node 1: Load Image (Input 1)
    workflow["1"]["inputs"]["image"] = image1_filename
    
    # Node 2: Load Image (Input 2)
    workflow["2"]["inputs"]["image"] = image2_filename
    
    # Node 5: GroundingDinoSAMSegment (Prompt)
    workflow["5"]["inputs"]["prompt"] = prompt_text
    
    # Optionally update threshold if supported by node 5 inputs
    # Check workflow template: "threshold": 0.3
    if "threshold" in workflow["5"]["inputs"]:
        workflow["5"]["inputs"]["threshold"] = threshold
        
    return workflow
