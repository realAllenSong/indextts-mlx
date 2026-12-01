<div align="center">

<h1>indextts-mlx</h1>

<p>在 Apple 芯片的 Mac 上直接跑 IndexTTS-2.5 声音克隆。<br>
模型只要下载一次，共 2.4 GB；运行时不需要 PyTorch、torchaudio、Transformers 和 librosa。</p>

<p><b>在 M3 Max 上，19.2 秒生成 23.3 秒的中英文语音，内存峰值 5.8 GB，全程禁止加载 PyTorch。</b>
<a href="evals/README.md">测量方法</a></p>

<p><a href="README.md">English</a> · <a href="https://huggingface.co/Oulasong/IndexTTS-2.5-MLX">Hugging Face 模型</a> · <a href="#安装">安装</a></p>

<p>
<img alt="代码许可：MIT" src="https://img.shields.io/badge/code-MIT-blue">
<img alt="模型许可：bilibili" src="https://img.shields.io/badge/model-bilibili%20Model%20Use%20License-orange">
<img alt="平台" src="https://img.shields.io/badge/platform-Apple%20Silicon-black">
<img alt="Python" src="https://img.shields.io/badge/python-3.10%E2%80%933.13-3776ab">
</p>

<img src="assets/hero.gif" alt="mlx-indextts generating speech in a terminal" width="760">
<br><sub>M3 Max 上真实运行，虚拟环境里没有安装 PyTorch；中文句子用 <code>voice.wav</code> 的音色读出（GIF 里听不到声音）。录制脚本：<code>promo/hero.tape</code>。</sub>

</div>

---

[IndexTTS-2.5](https://github.com/index-tts/index-tts)（哔哩哔哩）只要几秒钟的录音就能克隆音色，支持中文、英文、日语、西班牙语和阿拉伯语。这个仓库是一个打包好的发行版：MLX 移植来自 [vanch007](https://github.com/vanch007/mlx-indextts2)，MLX 参考音频前端来自 [blossomstack](https://github.com/blossomstack/mlx-indextts)。我们做的是：准备好一个可以直接下载的模型文件夹，去掉 MLX 之外最后几个运行时依赖，并把每一步怎么验证的都记录下来。大部分代码是他们写的，具体区别见[与其他 MLX 移植的对比](#这个仓库多做了什么与其他-mlx-移植对比)。

## 这个仓库多做了什么（与其他 MLX 移植对比）

| | 本仓库 | vanch007/mlx-indextts2 | blossomstack/mlx-indextts |
|---|---|---|---|
| 模型下载 | 一个 Hugging Face 仓库，2.4 GB | 权重 1.6 GB + W2V-BERT 2.3 GB | 需要自己转换（不发布权重） |
| 处理参考音色 | MLX | PyTorch + torchaudio + Transformers | MLX |
| 需要 librosa / numba | 不需要 | 需要 | 需要 |
| 安装 | `pip install`（不用额外选项） | `uv sync --extra v25`（会装 torch） | `pip install '.[native]'` |
| 64 GB 以下 Mac 的 MLX 缓存 | 上限 2 GB | 不设上限 | 不设上限（36 GB 的 Mac 上实测涨到 24.5 GB） |

对比时间 2026-12-01，对照 vanch007 v0.2.0（`a766636`）和 blossomstack `78e83f1` 的 README 与 pyproject。

具体改动：

- **一个文件夹：** 8-bit 合成权重、转换好的 CAMPPlus 和参考统计量（没有 `.pt` 文件），以及裁剪后的 W2V-BERT 2.0：IndexTTS 只用到前 17 层，所以只保留这 17 层，并存成 float16（0.8 GB，原版 2.3 GB）。裁剪后用 float32 计算，特征与原版逐位相同；存成 float16 后与完整模型的余弦相似度不低于 0.99997，用它生成的语音读回零错误。
- **不需要 librosa：** 梅尔滤波器和读音频改用 NumPy 和 soundfile。
- **默认走 MLX：** `reference_backend="auto"`，模型文件夹里有转换好的文件就用 MLX。日语分词器只在真的要说日语时才加载。参考音频的 Demucs 去噪需要 PyTorch，所以改成手动开启（`--denoise-ref`）。
- **内存有上限：** 64 GB 以下的 Mac，MLX 缓存上限设为 2 GB。不设上限时，36 GB 的 Mac 生成四句话缓存涨到 24.5 GB；设上限后峰值 5.8 GB，速度不变。

## 安装

Apple 芯片的 Mac，较新的 macOS（在 macOS 15 上测试），Python 3.10-3.13。

```sh
pip install "indextts-mlx @ git+https://github.com/realAllenSong/indextts-mlx"
hf download Oulasong/IndexTTS-2.5-MLX --local-dir models/IndexTTS-2.5-MLX
```

日语文本还需要：`pip install "indextts-mlx[japanese] @ git+https://github.com/realAllenSong/indextts-mlx"`。
模型遵循 bilibili 模型使用许可协议，下载前请先在[模型页面](https://huggingface.co/Oulasong/IndexTTS-2.5-MLX)阅读。

## 使用

```sh
mlx-indextts generate --model models/IndexTTS-2.5-MLX \
  --ref-audio voice.wav --text "今天天气不错，我们出去走走吧。" --output out.wav
```

`voice.wav` 是要克隆的声音，5-15 秒，最好只有一个人说话、背景安静。只使用你有权使用的录音。

在 Python 里：

```python
import soundfile as sf
from mlx_indextts import IndexTTSv25

tts = IndexTTSv25("models/IndexTTS-2.5-MLX", quantize_bits=8)   # 自动选用 MLX 前端
audio = tts.generate("今天天气不错，我们出去走走吧。", "voice.wav", language="zh", seed=2026)
sf.write("speech.wav", audio, tts.sample_rate)
```

`tts.stream(...)` 会逐段返回生成好的音频；`tts.save_speaker("voice.wav", "voice.npz")` 把音色缓存下来，下次不用重新处理。情感控制、批量生成和 blossomstack 的网页界面都保持不变，见 `mlx-indextts --help`。

## 怎么验证的

| 检查 | 结果 |
|---|---|
| 禁止加载 torch、torchaudio、transformers、librosa 后运行 | 4 句，19.2 秒生成 23.3 秒语音；MLX 内存峰值 5.8 GB |
| 裁剪后的 float16 W2V-BERT 对比完整 float32 模型 | 特征余弦 0.99997-0.999999；两者生成的语音读回都是零错误；音色相似度相差不超过 0.004 |
| MLX 参考前端对比 PyTorch 前端 | 特征相对误差不超过 4.2e-5；输出长度完全相同；处理一个音色 0.14-0.48 秒，原来 0.72-4.29 秒 |
| 8-bit 对比 fp32 合成权重，26 句 | 读回错误率相同，音色相似度都是 0.875，UTMOS 3.78 对 3.80；盲听听不出区别 |

机器：M3 Max，36 GB，macOS 15，MLX 0.31。脚本和原始数据：[evals/](evals/README.md)。

## 局限

- 只支持 Apple 芯片（MLX）。
- 这里只完整测试了中文和英文。日语、西班牙语、阿拉伯语沿用上游，没有重新测量。
- 速度取决于机器。上面的数字来自 M3 Max，芯片小一些会更慢。
- 从官方 PyTorch 版本转换模型仍然需要 PyTorch（`.[convert]`），只有运行不需要。
- 生僻的人名偶尔会读错，长篇内容最好分段并人工听一遍。

## 常见问题

**免费吗？** 代码是 MIT。模型按 bilibili 模型使用许可协议免费使用；月活超过 1 亿或年收入超过 10 亿元人民币需要另找 bilibili 授权，并且禁止部分高风险用途。使用前请阅读协议。

**会上传数据吗？** 不会。只有你运行 `hf download` 时才会下载，生成完全离线。

**和官方 IndexTTS 有什么不同？** 官方版本基于 PyTorch，主要面向 NVIDIA 显卡。这里通过 MLX 在 Apple 的 GPU 上运行，GPT 部分是 8-bit。

**哪里在用？** [ThunderTalk](https://github.com/realAllenSong/ThunderTalk)，一个免费的 macOS 本地语音工具，用这个文件夹提供 IndexTTS 音色。

## 许可

代码是 MIT（[LICENSE](LICENSE)），与它所基于的项目一致。改编自 IndexTTS 的文件保留 bilibili 条款，CAMPPlus 代码是 Apache-2.0，BigVGAN 和 Amphion 代码是 MIT，详见 [NOTICE](NOTICE)。仓库里不包含模型权重；发布的模型文件夹受 [bilibili 模型使用许可协议](licenses/LicenseRef-bilibili.txt)约束。

## 致谢

- [IndexTTS](https://github.com/index-tts/index-tts)，IndexTeam（哔哩哔哩）：模型本身。
- [vanch007/mlx-indextts2](https://github.com/vanch007/mlx-indextts2)：MLX 移植和 8-bit 转换。
- [blossomstack/mlx-indextts](https://github.com/blossomstack/mlx-indextts)：MLX 参考前端、原生资源转换、注意力与精度修复，以及 Metal 声码器内核。
- [W2V-BERT 2.0](https://huggingface.co/facebook/w2v-bert-2.0)（Meta，MIT）、[CAMPPlus](https://github.com/alibaba-damo-academy/3D-Speaker)（阿里达摩院，Apache-2.0）、[BigVGAN](https://github.com/NVIDIA/BigVGAN)（NVIDIA，MIT）、[Amphion](https://github.com/open-mmlab/Amphion)（MIT）。

问题和 bug：[issues](https://github.com/realAllenSong/indextts-mlx/issues)，或 song@entropinia.com。
