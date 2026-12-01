# Changelog

## 0.3.0 (2026-12-01)

First release of indextts-mlx, a packaged distribution of blossomstack/mlx-indextts `78e83f1`.

- **One model download:** [Oulasong/IndexTTS-2.5-MLX](https://huggingface.co/Oulasong/IndexTTS-2.5-MLX),
  2.4 GB, holds the 8-bit synthesis weights, the native reference assets and W2V-BERT 2.0 trimmed to the 17
  encoder layers IndexTTS reads, in float16 (0.8 GB instead of 2.3 GB). `scripts/build_single_folder.py`
  rebuilds it from a converted model.
- **Checked:** trimmed float16 W2V-BERT against the full float32 model, feature cosine 0.99997-0.999999;
  speech made with either read back with 0 errors and speaker similarity within 0.004.
- **No PyTorch or librosa at run time:** NumPy mel filters and soundfile loading; `reference_backend="auto"`
  picks MLX when the converted assets are present; the Japanese tokenizer loads only for Japanese text;
  Demucs denoising of references is opt-in. Measured with torch, torchaudio, transformers and librosa
  blocked: 23.3 s of speech in 19.2 s on an M3 Max.
- **Bounded memory:** MLX cache capped at 2 GB on Macs under 64 GB (unbounded before: 24.5 GB for four
  sentences on a 36 GB Mac; 5.8 GB peak after, same speed).
- `create_parser()` split out of the CLI; tests for each change (`tests/test_distribution.py`).
