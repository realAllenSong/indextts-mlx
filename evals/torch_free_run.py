"""Speak four lines from the single model folder with torch, torchaudio, transformers and librosa
blocked from importing; prints audio length, time and peak MLX memory.

    python evals/torch_free_run.py MODEL_DIR --voices DIR_WITH_REFERENCE_WAVS
"""
import argparse
import json
import sys
import time

for _m in ("torch", "torchaudio", "transformers", "librosa"):
    sys.modules[_m] = None                     # any import of these now fails

import mlx.core as mx  # noqa: E402
import numpy as np  # noqa: E402

LINES = [("zh1", "zh", "会议定在三月十五日下午两点半，地点在三楼的会议室。"),
         ("zh2", "zh", "那天晚上下着小雨，他撑着一把旧伞站在车站门口，看着最后一班公交车慢慢开远。"),
         ("en1", "en", "I have always thought that a good tool should feel like a pen that fits your hand."),
         ("en2", "en", "Wait, you sold the house? Without even telling me? I can't believe this!")]


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("model")
    ap.add_argument("--voices", required=True, help="folder with zh.wav and en.wav reference clips")
    ap.add_argument("--out", default="outputs/torch_free")
    a = ap.parse_args()
    import soundfile as sf
    from pathlib import Path

    from mlx_indextts.generate_v25 import IndexTTSv25
    out = Path(a.out)
    out.mkdir(parents=True, exist_ok=True)
    m = IndexTTSv25(model_dir=a.model, quantize_bits=8)
    rows = {}
    for key, lang, text in LINES:
        t = time.monotonic()
        audio = np.asarray(m.generate(text, f"{a.voices}/{lang}.wav", language=lang, seed=1234), np.float32).reshape(-1)
        rows[key] = {"audio_s": round(len(audio) / m.sample_rate, 2), "took_s": round(time.monotonic() - t, 2)}
        sf.write(out / f"{key}.wav", audio, m.sample_rate)
    print(json.dumps({"reference_backend": m.reference_backend, "lines": rows,
                      "peak_mlx_gb": round(mx.get_peak_memory() / 1e9, 2),
                      "torch_loaded": sys.modules.get("torch") is not None}, indent=1))


if __name__ == "__main__":
    main()
