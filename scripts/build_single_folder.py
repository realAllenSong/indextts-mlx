"""Assemble the single-download folder published as Oulasong/IndexTTS-2.5-MLX from a converted
model directory (see docs/assets.md): the synthesis weights and native reference assets, W2V-BERT 2.0
trimmed to encoder layers 0-16 in float16 under ``w2v-bert/``, the licence texts, and no PyTorch
``.pt`` files. No network access except fetching facebook/w2v-bert-2.0 if it is not cached.

    python scripts/build_single_folder.py models/mlx-v25-8bit models/IndexTTS-2.5-MLX
"""
import argparse
import shutil
from pathlib import Path

import numpy as np
from huggingface_hub import snapshot_download
from safetensors.numpy import load_file, save_file

NEEDED = ("config.yaml", "gpt.safetensors", "s2mel.safetensors", "bigvgan.safetensors", "codec.safetensors",
          "model_manifest.json", "multilingual_zh_ja_yue_char_del.tiktoken",
          "campplus.safetensors", "reference-stats.safetensors")
W2V_LAYERS = 17          # IndexTTS reads hidden_states[17]: the output of encoder layer 16


def main():
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("converted", type=Path)
    p.add_argument("output", type=Path)
    a = p.parse_args()
    missing = [f for f in NEEDED if not (a.converted / f).is_file()]
    if missing:
        p.error(f"{a.converted} lacks {', '.join(missing)}; convert it first (docs/assets.md)")
    if a.output.exists():
        p.error(f"{a.output} exists; choose a new folder")
    a.output.mkdir(parents=True)
    for f in a.converted.iterdir():
        if f.is_file() and f.suffix != ".pt" and f.name not in ("README.md",):
            shutil.copy2(f, a.output / f.name)
    root = Path(__file__).resolve().parents[1]
    shutil.copy2(root / "licenses" / "LicenseRef-bilibili.txt", a.output / "LICENSE")
    (a.output / "licenses").mkdir()
    shutil.copy2(root / "licenses" / "Apache-2.0.txt", a.output / "licenses" / "Apache-2.0.txt")
    src = Path(snapshot_download("facebook/w2v-bert-2.0",
                                 allow_patterns=["config.json", "preprocessor_config.json", "model.safetensors"]))
    w = load_file(str(src / "model.safetensors"))
    keep = {k: (v.astype(np.float16) if v.dtype.kind == "f" else v) for k, v in w.items()
            if not (k.startswith("encoder.layers.") and int(k.split(".")[2]) >= W2V_LAYERS)}
    out = a.output / "w2v-bert"
    out.mkdir()
    save_file(keep, str(out / "model.safetensors"),
              metadata={"source": "facebook/w2v-bert-2.0", "note": f"encoder layers 0-{W2V_LAYERS - 1}, float16"})
    for f in ("config.json", "preprocessor_config.json"):
        shutil.copy2(src / f, out / f)
    size = sum(f.stat().st_size for f in a.output.rglob("*") if f.is_file()) / 1e9
    print(f"{a.output}: {size:.2f} GB. Add a model card with the bilibili derivative notice before sharing it.")


if __name__ == "__main__":
    main()
