<div align="center">

<h1>indextts-mlx</h1>

<p>IndexTTS-2.5 voice cloning on Apple Silicon, ready to run.<br>
One 2.4 GB model download, and no PyTorch, torchaudio, Transformers or librosa at run time.</p>

<p><b>23.3 s of Chinese and English speech in 19.2 s on an M3 Max, peak memory 5.8 GB, with PyTorch blocked from importing.</b>
<a href="evals/README.md">How it was measured</a></p>

<p><a href="README.zh.md">中文文档</a> · <a href="https://huggingface.co/Oulasong/IndexTTS-2.5-MLX">Model on Hugging Face</a> · <a href="#install">Install</a></p>

<p>
<img alt="License: MIT (code)" src="https://img.shields.io/badge/code-MIT-blue">
<img alt="Model: bilibili licence" src="https://img.shields.io/badge/model-bilibili%20Model%20Use%20License-orange">
<img alt="Platform" src="https://img.shields.io/badge/platform-Apple%20Silicon-black">
<img alt="Python" src="https://img.shields.io/badge/python-3.10%E2%80%933.13-3776ab">
</p>

<img src="assets/hero.gif" alt="mlx-indextts generating speech in a terminal" width="760">
<br><sub>Real run on an M3 Max in a clean virtualenv without PyTorch; the Chinese sentence is spoken in the voice of <code>voice.wav</code> (audio is not shown in a GIF). Recorded with <code>promo/hero.tape</code>.</sub>

</div>

---

[IndexTTS-2.5](https://github.com/index-tts/index-tts) (bilibili) clones a voice from a few seconds of
audio and speaks Chinese, English, Japanese, Spanish and Arabic. This is a packaged distribution of the
MLX port by [vanch007](https://github.com/vanch007/mlx-indextts2), with the MLX reference front end by
[blossomstack](https://github.com/blossomstack/mlx-indextts): it adds a ready-made model folder, removes the
last run-time dependencies outside MLX, and records how each step was checked. Most of the code is theirs;
see [the comparison](#what-this-repo-adds-compared-with-the-other-mlx-ports).

## What this repo adds, compared with the other MLX ports

| | Here | vanch007/mlx-indextts2 | blossomstack/mlx-indextts |
|---|---|---|---|
| Model download | one Hugging Face repo, 2.4 GB | weights 1.6 GB + W2V-BERT 2.3 GB | you convert the assets yourself (no weights published) |
| Preparing a reference voice | MLX | PyTorch + torchaudio + Transformers | MLX |
| librosa / numba needed | no | yes | yes |
| Install | `pip install` (no extras) | `uv sync --extra v25` (includes torch) | `pip install '.[native]'` |
| MLX memory cache on Macs under 64 GB | capped at 2 GB | unbounded | unbounded (measured 24.5 GB on a 36 GB Mac) |

Compared on 2026-12-01 against vanch007 v0.2.0 (`a766636`) and blossomstack `78e83f1`, from their READMEs
and pyproject files.

Changes in detail:

- **One folder:** the 8-bit synthesis weights, the converted CAMPPlus and reference statistics (no `.pt`
  files), and W2V-BERT 2.0 trimmed to the 17 encoder layers IndexTTS reads, stored in float16 (0.8 GB
  instead of 2.3 GB). The trimmed encoder gives bit-identical features in float32; in float16 the cosine
  similarity to the full model is 0.99997 or higher, and speech made with it read back with 0 errors.
- **No librosa:** mel filters and audio loading in NumPy and soundfile.
- **Native by default:** `reference_backend="auto"` uses MLX whenever the converted assets are in the model
  folder. Japanese text loads its tokenizer only when Japanese is spoken. Demucs denoising of the reference
  is opt-in (`--denoise-ref`), since it needs PyTorch.
- **Bounded memory:** the MLX buffer cache is capped at 2 GB on Macs under 64 GB. Without the cap, four
  sentences reached 24.5 GB on a 36 GB Mac; with it, peak memory was 5.8 GB at the same speed.

## Install

Apple Silicon Mac with a recent macOS (tested on macOS 15), Python 3.10-3.13.

```sh
pip install "indextts-mlx @ git+https://github.com/realAllenSong/indextts-mlx"
hf download Oulasong/IndexTTS-2.5-MLX --local-dir models/IndexTTS-2.5-MLX
```

Japanese text also needs `pip install "indextts-mlx[japanese] @ git+https://github.com/realAllenSong/indextts-mlx"`.
The model is under the bilibili Model Use License: read it on the
[model page](https://huggingface.co/Oulasong/IndexTTS-2.5-MLX) before downloading.

## Use

```sh
mlx-indextts generate --model models/IndexTTS-2.5-MLX \
  --ref-audio voice.wav --text "今天天气不错，我们出去走走吧。" --output out.wav
```

`voice.wav` is 5-15 s of the voice to clone, ideally one speaker with little background noise. Use only
recordings you have the right to use.

From Python:

```python
import soundfile as sf
from mlx_indextts import IndexTTSv25

tts = IndexTTSv25("models/IndexTTS-2.5-MLX", quantize_bits=8)   # MLX front end chosen automatically
audio = tts.generate("Hello. The garden is quiet this evening.", "voice.wav", language="en", seed=2026)
sf.write("speech.wav", audio, tts.sample_rate)
```

`tts.stream(...)` yields finished segments as they are made; `tts.save_speaker("voice.wav", "voice.npz")`
caches a voice so it is not prepared again. Emotion control, batch generation and the web UI from
blossomstack are unchanged; see `mlx-indextts --help`.

## How it was checked

| Check | Result |
|---|---|
| Torch-free run (torch, torchaudio, transformers, librosa blocked) | 4 lines, 23.3 s of speech in 19.2 s; peak MLX memory 5.8 GB |
| Trimmed float16 W2V-BERT against the full float32 model | feature cosine 0.99997-0.999999; read-back errors 0 with either; speaker similarity within 0.004 |
| MLX reference front end against the PyTorch one | features within 4.2e-5 relative; identical output length; 0.14-0.48 s to prepare a voice instead of 0.72-4.29 s |
| 8-bit against fp32 synthesis weights, 26 lines | same read-back error, speaker similarity 0.875 for both, UTMOS 3.78 against 3.80; no difference heard blind |

Machine: M3 Max, 36 GB, macOS 15, MLX 0.31. Scripts and raw results: [evals/](evals/README.md).

## Limitations

- Apple Silicon only (MLX).
- Chinese and English were tested end to end here. Japanese, Spanish and Arabic come from upstream and were
  not re-measured.
- Speed depends on the Mac. The run above was on an M3 Max; smaller chips will be slower.
- Converting from the original PyTorch release still needs PyTorch (`.[convert]`); only running does not.
- The model sometimes mispronounces rare names, and long passages should be split and checked by ear.

## FAQ

**Is it free?** The code is MIT. The model is free to use under the bilibili Model Use License, which needs a
separate licence from bilibili above 100 million monthly users or RMB 1 billion yearly revenue, and forbids
some high-risk uses. Read it before use.

**Does anything leave my Mac?** No. Downloads happen only when you run `hf download`; generation is offline.

**How is it different from the official IndexTTS?** The official release runs on PyTorch with an NVIDIA GPU in
mind. This runs on Apple's GPU through MLX, with an 8-bit GPT.

**Where is it used?** [ThunderTalk](https://github.com/realAllenSong/ThunderTalk), a free local voice
toolkit for macOS, uses this folder for its IndexTTS voices.

## License

The code is MIT ([LICENSE](LICENSE)), as in the projects it builds on. Files adapted from IndexTTS keep
the bilibili terms, CAMPPlus code is Apache-2.0, and BigVGAN and Amphion code are MIT; see
[NOTICE](NOTICE). The model weights are not in this repository; the published folder is governed by the
[bilibili Model Use License Agreement](licenses/LicenseRef-bilibili.txt).

## Acknowledgments

- [IndexTTS](https://github.com/index-tts/index-tts) by IndexTeam (bilibili): the model.
- [vanch007/mlx-indextts2](https://github.com/vanch007/mlx-indextts2): the MLX port and the 8-bit conversion.
- [blossomstack/mlx-indextts](https://github.com/blossomstack/mlx-indextts): the MLX reference front end,
  native asset conversion, attention and precision fixes, and the Metal vocoder kernel.
- [W2V-BERT 2.0](https://huggingface.co/facebook/w2v-bert-2.0) (Meta, MIT),
  [CAMPPlus](https://github.com/alibaba-damo-academy/3D-Speaker) (Alibaba DAMO Academy, Apache-2.0),
  [BigVGAN](https://github.com/NVIDIA/BigVGAN) (NVIDIA, MIT), [Amphion](https://github.com/open-mmlab/Amphion) (MIT).

Questions and bugs: [issues](https://github.com/realAllenSong/indextts-mlx/issues), or song@entropinia.com.
