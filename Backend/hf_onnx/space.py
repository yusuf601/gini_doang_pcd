import os

import spaces

os.environ["TILIK_DETAIL_MAP"] = "1"
os.environ["TILIK_RUNTIME"] = "onnx"

import uvicorn
from app import app

if __name__ == "__main__":
    uvicorn.run(app, host="0.0.0.0", port=7860)
