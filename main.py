import time
import torch

device = "cuda" if torch.cuda.is_available() else "cpu"
print(torch.__version__, "device:", device)

model = torch.hub.load("facebookresearch/pytorchvideo", "x3d_s", pretrained=True, trust_repo=True)
model = model.eval().to(device)
x = torch.randn(1, 3, 13, 182, 182, device=device)  # batch, channels, frames, height, width

def sync():
    if device == "cuda":
        torch.cuda.synchronize()

with torch.no_grad():
    model(x); sync()            # warm-up run
    t = time.time()
    for _ in range(20):
        model(x)
    sync()
print((time.time() - t) / 20 * 1000, "ms per clip on", device)