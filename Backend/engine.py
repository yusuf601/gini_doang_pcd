import cv2
import onnxruntime as ort

from fetch_model import MODEL, ensure_model
from pipeline import VERSION, format_prediction, preprocess


def load():
    ensure_model()
    cv2.setNumThreads(1)
    options = ort.SessionOptions()
    options.intra_op_num_threads = 2
    options.enable_cpu_mem_arena = False
    return ort.InferenceSession(str(MODEL), options, providers=['CPUExecutionProvider'])


def predict(session, stream):
    tensor = preprocess(stream)
    probs = session.run(['calibrated_probabilities'], {'input_rgb_imagenet_norm': tensor})[0][0]
    return format_prediction(probs)
