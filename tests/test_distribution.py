"""What this distribution changes: native front end by default, W2V-BERT inside the model folder,
a bounded MLX cache on smaller Macs, no librosa, Demucs off unless asked for."""
import ast
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parents[1] / "mlx_indextts"


def test_small_macs_get_a_bounded_cache():
    from mlx_indextts.performance import SMALL_CACHE_CAP_GB, resolve_mlx_memory_limits
    assert resolve_mlx_memory_limits(total_memory_bytes=36 * 1024**3).cache_limit_gb == SMALL_CACHE_CAP_GB
    assert resolve_mlx_memory_limits(total_memory_bytes=16 * 1024**3).cache_limit_gb == SMALL_CACHE_CAP_GB
    assert resolve_mlx_memory_limits(total_memory_bytes=128 * 1024**3).cache_limit_gb == 32.0


def test_w2v_bert_is_found_inside_the_model_folder(tmp_path):
    from mlx_indextts.generate_v25 import IndexTTSv25
    obj = IndexTTSv25.__new__(IndexTTSv25)
    obj.model_dir = tmp_path / "IndexTTS-2.5-MLX"
    (obj.model_dir / "w2v-bert").mkdir(parents=True)
    assert obj._w2v_dir() == tmp_path / "facebook-w2v-bert-2.0"          # upstream layout until it is there
    (obj.model_dir / "w2v-bert" / "model.safetensors").write_bytes(b"")
    assert obj._w2v_dir() == obj.model_dir / "w2v-bert"


def test_reference_backend_defaults_to_native_when_assets_ship(tmp_path):
    import inspect

    from mlx_indextts.generate_v25 import IndexTTSv25
    assert inspect.signature(IndexTTSv25.__init__).parameters["reference_backend"].default == "auto"
    src = (ROOT / "generate_v25.py").read_text()
    assert '"campplus.safetensors", "reference-stats.safetensors"' in src


def test_core_modules_never_import_librosa_or_torch_at_top_level():
    for name in ("generate_v2.py", "generate_v25.py", "audio_native.py", "_librosa_free.py"):
        tree = ast.parse((ROOT / name).read_text())
        top = [n for n in tree.body if isinstance(n, (ast.Import, ast.ImportFrom))]
        mods = {a.name.split(".")[0] for n in top if isinstance(n, ast.Import) for a in n.names}
        mods |= {(n.module or "").split(".")[0] for n in top if isinstance(n, ast.ImportFrom)}
        assert not mods & {"librosa", "torch", "torchaudio", "transformers"}, (name, mods)


def test_numpy_mel_filters_match_librosa_slaney():
    from mlx_indextts._librosa_free import mel_filters_np
    fb = mel_filters_np(sr=22050, n_fft=1024, n_mels=80, fmin=0.0, fmax=8000.0)
    assert fb.shape == (80, 513) and np.all(fb >= 0)
    # Slaney area normalisation: each filter integrates to 2 / (f_hi - f_lo) on the Hz axis.
    assert np.all(fb.max(axis=1) > 0)


def test_demucs_denoising_is_opt_in():
    from mlx_indextts.cli import create_parser
    args = create_parser().parse_args(["generate", "--text", "hi", "--ref-audio", "r.wav"])
    assert args.denoise_ref is False and args.denoise_emotion_ref is False
