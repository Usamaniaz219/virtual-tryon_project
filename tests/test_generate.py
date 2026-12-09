"""Tests for the ComfyUI wrapper, with ComfyUI itself mocked out."""
import io
import json

import pytest
from fastapi.testclient import TestClient

from comfy_api import main
from comfy_api.service import comfy_image_ref


class FakeWebSocket:
    """Reports that the queued prompt finished straight away."""

    def connect(self, url):
        pass

    def recv(self):
        return json.dumps({"type": "executing", "data": {"node": None, "prompt_id": "p1"}})

    def close(self):
        pass


@pytest.fixture
def comfy(monkeypatch):
    """Mock ComfyUI; uploads are stored under the names in `stored_names`."""
    state = {"stored_names": {}, "queued_workflow": None}

    def fake_upload(file_bytes, filename):
        return {"name": state["stored_names"].get(filename, filename), "subfolder": "", "type": "input"}

    def fake_urlopen(req):
        state["queued_workflow"] = json.loads(req.data)["prompt"]
        return io.BytesIO(json.dumps({"prompt_id": "p1"}).encode())

    monkeypatch.setattr(main, "upload_image_bytes", fake_upload)
    monkeypatch.setattr(main.websocket, "WebSocket", FakeWebSocket)
    monkeypatch.setattr("urllib.request.urlopen", fake_urlopen)
    monkeypatch.setattr(main, "get_history", lambda pid: {
        pid: {"outputs": {"9": {"images": [{"filename": "out.png", "subfolder": "", "type": "output"}]}}}
    })
    monkeypatch.setattr(main, "get_image", lambda *a: b"PNGDATA")
    return state


def post(client, person="person.png", garment="garment.png"):
    return client.post(
        "/generate",
        files={"image1": (person, b"p"), "image2": (garment, b"g")},
        data={"prompt": "dress", "threshold": "0.4"},
    )


def test_workflow_uses_names_comfyui_stored_the_uploads_under(comfy):
    # ComfyUI already had different files called person.png and garment.png
    comfy["stored_names"] = {"person.png": "person (1).png", "garment.png": "garment (3).png"}

    res = post(TestClient(main.app))

    assert res.status_code == 200
    assert res.content == b"PNGDATA"
    wf = comfy["queued_workflow"]
    assert wf["1"]["inputs"]["image"] == "person (1).png"
    assert wf["2"]["inputs"]["image"] == "garment (3).png"
    assert wf["5"]["inputs"]["prompt"] == "dress"
    assert wf["5"]["inputs"]["threshold"] == 0.4


def test_comfy_image_ref_includes_subfolder():
    assert comfy_image_ref({"name": "a.png", "subfolder": ""}) == "a.png"
    assert comfy_image_ref({"name": "a.png", "subfolder": "uploads"}) == "uploads/a.png"


def test_errors_return_json_without_traceback(monkeypatch):
    def boom(*a, **k):
        raise ConnectionRefusedError("ComfyUI is down")

    monkeypatch.setattr(main, "upload_image_bytes", boom)
    res = post(TestClient(main.app))

    assert res.status_code == 500
    assert res.json() == {"error": "Image generation failed. Check that ComfyUI is running."}
    assert "Traceback" not in res.text
