import os

import spaces  # Initialize ZeroGPU before loading Gradio or Torch.

os.environ["TILIK_RUNTIME"] = "zerogpu"

from app import app

if __name__ == "__main__":
    import uvicorn

    uvicorn.run(app, host="0.0.0.0", port=int(os.getenv("PORT", "7860")))
