# Contributing

Bug reports and pull requests are welcome.

## Getting started

```sh
git clone https://github.com/realAllenSong/indextts-mlx
cd indextts-mlx
python3.12 -m venv .venv && .venv/bin/pip install -e '.[japanese,dev]'
.venv/bin/python -m pytest -q
```

Metal tests need an Apple Silicon Mac. Tests that compare against PyTorch need the `dev` extra.

## Pull requests

- Open an issue first for larger changes.
- Include a test.
- Claims about speed, memory or quality need the script and its raw result under `evals/`.
- Keep model weights, generated voices and recordings of people out of commits.

Improvements to the MLX port itself are often better sent upstream to
[blossomstack/mlx-indextts](https://github.com/blossomstack/mlx-indextts) or
[vanch007/mlx-indextts2](https://github.com/vanch007/mlx-indextts2).

By contributing you agree that your contribution is licensed under the MIT License of this repository.
Questions: open an issue, or write to song@entropinia.com.
