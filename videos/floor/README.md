# Constructing $\lfloor x \rfloor$ in Graphwar (`videos/floor`)

- **YouTube**: https://www.youtube.com/watch?v=K0bDfRCjbIQ
- **Bilibili**: https://www.bilibili.com/video/BV1fKUWzKENM
- **Source article**: [`draft.md`](./draft.md)
- **Narration & subtitles**: [`subtitles/en.json`](./subtitles/en.json) · [`script/narration_en.md`](./script/narration_en.md)

A 9-chapter (23:06) Manim video exploring how to construct approximations of the floor function $\lfloor x \rfloor$ inside **Graphwar** using only its 13 smooth elementary operators, surviving Graphwar I's adaptive step-halving engine (`optimize/Function` `Function.java`), collapsing the normal-mode formula down to 4 occurrences of $x$, and examining three DLC constructions (ODE `y'`/`y''` with Dirac delta trains, fixed-point iteration, and Rademacher binary waves).

## Playable Graphwar Formulas

- **Normal mode (`y`, 4 occurrences of `x`, $M = 500$)**:
  ```text
  x-0.5+(pi(1-2/(1+e^(500sin(pix))))^2)/(tan(pix)(4+sqrt(34+(2pi/tan(pix))^2)))
  ```
- **First-order ODE mode (`y'`, Lorentzian kernel, $a = 0.01$)**:
  ```text
  0.01/(sin(pix)^2+0.01^2)
  ```

## Chapters

| Scene | Timestamp | Title | Module |
| :---: | :---: | :--- | :--- |
| `s01` | `00:00` | Introduction | [`scenes/s01_intro.py`](./scenes/s01_intro.py) |
| `s02` | `02:25` | Trivial Solutions & Finnley's Answers | [`scenes/s02_trivial_finnley.py`](./scenes/s02_trivial_finnley.py) |
| `s03` | `05:24` | Approximating $\arctan(x)$ | [`scenes/s03_arctan_evolution.py`](./scenes/s03_arctan_evolution.py) |
| `s04` | `09:25` | Breakpoints & Continuous Cotangent | [`scenes/s04_breakpoints_cot.py`](./scenes/s04_breakpoints_cot.py) |
| `s05` | `12:31` | The End?: Collapsing to Four $x$'s | [`scenes/s05_plot_twist.py`](./scenes/s05_plot_twist.py) |
| `s06` | `15:56` | DLC 1: Differential Equations ($y'$ and $y''$) | [`scenes/s06_dlc_ode.py`](./scenes/s06_dlc_ode.py) |
| `s07` | `18:41` | DLC 2: Fixed-Point Iteration | [`scenes/s07_dlc_fixed_points.py`](./scenes/s07_dlc_fixed_points.py) |
| `s08` | `20:11` | DLC 3: Rademacher Binary Waves | [`scenes/s08_dlc_rademacher.py`](./scenes/s08_dlc_rademacher.py) |
| `s09` | `22:10` | Summary & Outro | [`scenes/s09_outro_summary.py`](./scenes/s09_outro_summary.py) |

## Floor-Specific Helpers

Run from the repository root:

```bash
# Regenerate curated crops from videos/floor/rawpics/ -> videos/floor/assets/crops/
python videos/floor/scripts/crop_assets.py

# Render 1080p Manim thumbnails into outputs/floor/final_1080p60/thumbnails/
python videos/floor/scripts/render_thumbnail.py
```

For full TTS, rendering, SRT, audio mixing, and subtitle compositing commands, see the root [`README.md`](../../README.md) with `--video floor`.
