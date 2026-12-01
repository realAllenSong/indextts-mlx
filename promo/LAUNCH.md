# Launch plan (drafts; the owner decides and posts)

Order, after the owner says go:

1. Make the Hugging Face model repo and the GitHub repo public; enable CI and check it passes.
2. Tag v0.3.0 and publish the release with the CHANGELOG text.
3. Let the upstream authors know, politely, in an issue or discussion on each repo (drafts below). Offer the
   librosa-free mel, the cache cap and the lazy Japanese tokenizer as pull requests if they want them.
4. Lists: awesome-mlx (merges in days), Awesome-Text-to-Speech. One line each, matching their format.
5. X post (below). Optional: r/LocalLLaMA, V2EX, 即刻 (drafts below; the owner posts by hand).

## Upstream note (vanch007/mlx-indextts2, blossomstack/mlx-indextts)

> Thanks for the MLX port. I packaged it (with blossomstack's MLX front end) as a single 2.4 GB model folder
> that runs without PyTorch or librosa: https://github.com/realAllenSong/indextts-mlx, weights at
> https://huggingface.co/Oulasong/IndexTTS-2.5-MLX. Your work is credited in the README and NOTICE. A few
> small changes might be useful upstream (NumPy mel filters instead of librosa, a 2 GB MLX cache cap on Macs
> under 64 GB, creating the Japanese tokenizer lazily); happy to open PRs if you'd like them.

## awesome-mlx line

`- [indextts-mlx](https://github.com/realAllenSong/indextts-mlx) - IndexTTS-2.5 voice cloning on Apple Silicon in one 2.4 GB download, no PyTorch.`

## X (English)

IndexTTS-2.5 voice cloning, running on a Mac with MLX:
- one 2.4 GB download (weights + speaker encoders)
- no PyTorch, torchaudio or librosa at run time
- 23.3 s of speech in 19.2 s on an M3 Max, 5.8 GB peak memory

Built on vanch007's and blossomstack's MLX ports. Code MIT, model under bilibili's licence.
github.com/realAllenSong/indextts-mlx

## 即刻 / V2EX (中文)

IndexTTS-2.5 声音克隆现在可以在 Mac 上直接跑了：模型只要下载一个 2.4 GB 的文件夹，运行时不需要 PyTorch 和 librosa。M3 Max 上 19.2 秒生成 23.3 秒语音，内存峰值 5.8 GB。基于 vanch007 和 blossomstack 的 MLX 移植。代码 MIT，模型遵循 bilibili 模型使用许可。
github.com/realAllenSong/indextts-mlx

Test conditions for every post: M3 Max 36 GB, macOS 15, MLX 0.31, Chinese and English lines (evals/).
