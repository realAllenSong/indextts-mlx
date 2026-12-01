# Evals

Every number in the README comes from a file in `results/`. Machine: Apple M3 Max, 36 GB, macOS 15, MLX 0.31.

| Result | What it shows | How to rerun |
|---|---|---|
| `torch_free_run.json` | Four lines (23.3 s of speech) in 19.2 s, peak MLX memory 5.8 GB, with torch/torchaudio/transformers/librosa blocked | `python evals/torch_free_run.py models/IndexTTS-2.5-MLX --voices VOICES` |
| `w2v_float16.json` | Trimmed float16 W2V-BERT against the full float32 model: cosine 0.99997-0.999999; trimming alone is bit-identical | `python evals/w2v_float16.py models/IndexTTS-2.5-MLX clip1.wav clip2.wav …` |
| `w2v_float16_readback.json` | Speech made with either encoder: 0 read-back errors on all lines, speaker similarity within 0.004 | generate with each encoder, then transcribe and compare (any ASR) |
| `native_vs_torch_features.json`, `native_vs_torch_timing.json` | MLX reference front end against the PyTorch one: features within 4.2e-5 relative, same output length; reference prep 0.14-0.48 s instead of 0.72-4.29 s | `scripts/benchmark_native.py` (needs the `reference` extra) |
| `quantization_8bit_vs_fp32.json` | 8-bit against fp32 weights on 26 lines: same accuracy, speaker similarity 0.875 for both, UTMOS 3.78 vs 3.80 | measured with ThunderTalk's TTS study harness |

The reference clips are short (5-10 s) studio-clean voices. Results on noisy references will differ.
