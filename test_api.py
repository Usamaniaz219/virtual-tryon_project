
import requests
import io

def test_api():
    url = "http://127.0.0.1:8000/generate"
    
    # Create dummy images
    img_data = b'\x89PNG\r\n\x1a\n\x00\x00\x00\rIHDR\x00\x00\x00\x01\x00\x00\x00\x01\x08\x06\x00\x00\x00\x1f\x15\xc4\x89\x00\x00\x00\nIDATx\x9cc\x00\x01\x00\x00\x05\x00\x01\r\n-\xb4\x00\x00\x00\x00IEND\xaeB`\x82'
    
    files = {
        'image1': ('test1.png', img_data, 'image/png'),
        'image2': ('test2.png', img_data, 'image/png')
    }
    data = {"prompt": "shirt", "threshold": 0.3}
    
    try:
        print("Sending request...")
        res = requests.post(url, files=files, data=data, timeout=300) # High timeout for comfy
        print(f"Status: {res.status_code}")
        if res.status_code == 200:
            with open("api_result.png", "wb") as f:
                f.write(res.content)
            print("Successfully saved api_result.png")
        else:
            print(res.text)
    except Exception as e:
        print(f"Failed: {e}")

if __name__ == "__main__":
    test_api()
