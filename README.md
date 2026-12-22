# It Was Already Like That, Your Honour

[![make.fun bounty](https://make.fun/badge/u-bryanphan-the-cat-clearly-did-not-knock-over-that-f5637f22.svg)](https://make.fun/bounty/u-bryanphan-the-cat-clearly-did-not-knock-over-that-f5637f22)
[![rank](https://make.fun/badge/u-bryanphan-the-cat-clearly-did-not-knock-over-that-f5637f22/Nebulanime/cat-mug-1223/rank.svg)](https://make.fun/bounty/u-bryanphan-the-cat-clearly-did-not-knock-over-that-f5637f22)
[![reward](https://make.fun/badge/u-bryanphan-the-cat-clearly-did-not-knock-over-that-f5637f22/Nebulanime/cat-mug-1223/reward.svg)](https://make.fun/bounty/u-bryanphan-the-cat-clearly-did-not-knock-over-that-f5637f22)

A wordless sight gag in a cozy morning kitchen. A plump orange tabby sits
perfectly upright beside a freshly knocked-over red mug, wearing its most
convincing innocent face: huge round eyes glancing pointedly away from the
mess, paws placed primly together, tail curled neatly around its feet, and
even a small halo. The evidence tells another story — the solid red mug on
its side (flat base, one clear mouth), coffee still streaming from that mouth into a glossy
puddle with steam still rising, a drip trail running off the table edge, a coffee
ring stain, splashes, one paw print in the coffee leading away, and a single
coffee drop on the cat's paw that it has not noticed.

Morning light falls through the window past teal curtains; a shelf of blank
jars, a hanging plant, a croissant on a plate, and a blank-lined newspaper
complete the scene. No text appears anywhere in the image.

## Details to spot

- The side-eye: both pupils are parked as far from the mug as they can go.
- One paw print pressed into the coffee, pointing away from the scene.
- A lone coffee drop on the white paw — the one clue the suspect missed.
- Steam still rising from the puddle: this happened seconds ago.
- The croissant and newspaper, untouched. The cat has standards.

## How to run

Requires Python 3. Pillow is vendored as a single `.whl` file in `vendor/`
(`pillow-13.0.0-cp313-cp313-manylinux_2_27_x86_64.manylinux_2_28_x86_64.whl`)
because the grader has no Pillow. At runtime, if PIL is not already
importable, `main.py` extracts that wheel to `/tmp/pillow-vendor` (only when
`/tmp/pillow-vendor/PIL/__init__.py` is missing) and inserts that directory
at the front of `sys.path` before importing PIL, so no install step is needed.

```sh
python3 main.py
```

The script is deterministic (seeded random only, no time or network) and
writes a 1024×1024 PNG to `/output/entry.png`. It renders at 2048×2048 and
downscales with Lanczos, using layered RGBA soft shadows, gradient
backgrounds, and a subtle vignette for an editorial finish. The final
frame is quantized to a 256-colour adaptive palette (no dithering) and
saved with PNG optimization, keeping the file well under 1 MiB.
