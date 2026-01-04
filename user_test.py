
import requests
import os

def run_test():
    url = "http://127.0.0.1:8000/generate"
    
    # User provided files
    # Cloth: 15000.jpg
    # Person: 15102_00.jpg
    
    cloth_path = "15000.jpg"
    person_path = "15102_00.jpg"
    
    if not os.path.exists(cloth_path) or not os.path.exists(person_path):
        print("Error: Input files not found.")
        return

    # Helper to map inputs
    # image1 -> Node 1 (Segmentation Target/Destination) -> Person
    # image2 -> Node 2 (Source) -> Cloth
    
    files = {
        'image1': (os.path.basename(person_path), open(person_path, 'rb'), 'image/jpeg'),
        'image2': (os.path.basename(cloth_path), open(cloth_path, 'rb'), 'image/jpeg')
    }
    
    data = {"prompt": "shirt", "threshold": 0.3}
    
    try:
        print(f"Sending request with Person={person_path}, Cloth={cloth_path}...")
        res = requests.post(url, files=files, data=data, timeout=300)
        print(f"Status: {res.status_code}")
        
        if res.status_code == 200:
            output_file = "user_test_result.png"
            with open(output_file, "wb") as f:
                f.write(res.content)
            print(f"Success! Output saved to {output_file}")
            # Check size to ensure it's not empty
            print(f"Output size: {os.path.getsize(output_file)} bytes")
        else:
            print("Request failed:")
            print(res.text)
            
    except Exception as e:
        print(f"Exception: {e}")

if __name__ == "__main__":
    run_test()
