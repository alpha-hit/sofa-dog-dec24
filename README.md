# One Image: Dog Pretending It Never Touched the Sofa Cushion

A single original square image (1024×1024 PNG): a golden retriever sits
bolt-upright and proud in the middle of an exploded teal sofa cushion —
fluff on its nose, ear and head, eyes slid sideways, flat "I know
nothing" mouth — while cushion stuffing covers the sofa, floor and air.
The torn dark cushion cavity frames the dog so the joke reads at
thumbnail size.

## Run

```sh
python3 main.py
```

Writes `entry.png` to `$MAKEFUN_OUTPUT_DIR` (default `/output`,
falling back to `./entry.png`). Stdlib only, fully deterministic:
scanline shape primitives on a supersampled buffer, box downsample,
PNG encoded with `struct` + `zlib`. The generated `entry.png` is
included in this repo.

## Test

```sh
python3 test_entry.py
```

Verifies `entry.png` is a valid PNG of exactly 1024×1024.

MIT licensed — see `LICENSE`.
