"""Compare the trimmed float16 W2V-BERT in the model folder with the full float32 original
(facebook/w2v-bert-2.0) on reference clips: relative max difference and cosine of hidden_states[17].

    python evals/w2v_float16.py MODEL_DIR CLIP.wav [CLIP.wav ...]
"""
import sys

import mlx.core as mx
import numpy as np
import soundfile as sf
from huggingface_hub import snapshot_download

from mlx_indextts.audio_native import resample, seamless_features
from mlx_indextts.models.w2v_bert import W2VBert


def main():
    model, clips = sys.argv[1], sys.argv[2:]
    full = W2VBert(snapshot_download("facebook/w2v-bert-2.0", allow_patterns=["config.json", "model.safetensors"]))
    small = W2VBert(f"{model}/w2v-bert")
    for clip in clips:
        a, sr = sf.read(clip, dtype="float32", always_2d=True)
        f, m = seamless_features(resample(mx.mean(mx.array(a[:sr * 15]), axis=1), sr, 16000))
        x = np.array(small(f, m).astype(mx.float32))
        y = np.array(full(f, m).astype(mx.float32))
        print(clip, f"rel_max {np.abs(x - y).max() / np.abs(y).max():.2e}",
              f"cosine {float((x * y).sum() / np.linalg.norm(x) / np.linalg.norm(y)):.6f}")


if __name__ == "__main__":
    main()
