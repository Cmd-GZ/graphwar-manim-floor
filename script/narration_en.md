# Narration Script (Pure English — Beat-Indexed for Future TTS & Bilingual Subtitles)

> Every `beat_id` below matches `self.start_beat("<beat_id>")` in `src/scenes/`.
> Once you generate English TTS audio clips per beat, save their durations into a JSON file
> `{ "s01_b01": 6.4, ... }` and set `BEAT_TIMINGS_JSON=/path/to/timings.json` before re-rendering
> to auto-sync the entire video to your voiceover.

---

## Chapter 1 — The Challenge (`s01_intro.py`)

### `s01_b01`
Can you build the floor function — a staircase full of sharp vertical jumps — inside a math artillery game that doesn't give you `floor`, `mod`, or even inverse trig?

### `s01_b02`
This is Graphwar: you type a mathematical function, the game shifts it vertically through your soldier, and fires your projectile from left to right around circular obstacles to take out enemies on the other side.

### `s01_b03`
Here's the catch. Graphwar only allows thirteen basic operators: addition, subtraction, multiplication, division, powers, square roots, logarithms, absolute value, sine, cosine, tangent, and exponential. No `floor`, no `mod`, no `arctan`, no `arcsin`, no sign function, and no piecewise `if`.

### `s01_b04`
Even worse, the exact floor function has jump discontinuities at every integer, which Graphwar's engine cannot draw directly. So our quest breaks into two subquestions: first, how do we accurately approximate `floor(x)` using only Graphwar's allowed operators? And second, how do we make it actually survive Graphwar's game engine without terminating mid-air?

---

## Chapter 2 — Trivial Solutions & Community Rescue (`s02_trivial_finnley.py`)

### `s02_b01`
Let's start with the two textbook approaches — and see why both immediately fall short.

### `s02_b02`
First, the Fourier series of the sawtooth wave gives an exact limit using pure sines. Watch what happens as we add more terms: from $N = 1$, to $3$, to $10$, $25$, and $60$.

### `s02_b03`
Convergence is painfully slow — even with sixty terms, the error away from integers is still around $0.02$. And zooming into $x = 1$ reveals the notorious Gibbs phenomenon: a permanent nine-percent overshoot that never disappears no matter how large $N$ gets.

### `s02_b04`
Second, since Graphwar's domain is $[-25, 25)$, we could just add fifty-one steep sigmoid step functions together. That gives arbitrary precision and survives Graphwar smoothly — except the expression is over a thousand characters long, totally unusable in a real match.

### `s02_b05`
Stuck after those early tries, I posted the question in the official Graphwar Discord. Within hours, a member named Finnley came back with two remarkably clever answers.

### `s02_b06`
His first formula switches smoothly between two shifted sine-squared pieces with a small harmonic correction, reaching about $0.02$ error away from integers.

### `s02_b07`
His second answer blends two tangent-powered sigmoids and pushes the error down to $0.0005$ — vastly shorter than the trivial solutions and natively runnable in Graphwar. Still, could we find an even cleaner, more principled construction?

---

## Chapter 3 — The Arctangent Path (`s03_arctan_evolution.py`)

### `s03_b01`
That led me down a completely different path: the arctangent of the cotangent.

### `s03_b02`
Start with $\cot(\pi x) = 1/\tan(\pi x)$. Apply $\frac{1}{\pi}\arctan$, and all those infinite asymptotes fold neatly into a perfect periodic sawtooth. Add $x - \frac{1}{2}$, and you get the exact floor function everywhere off the integers! Just one problem: Graphwar has no `arctan`. So we need to build `arctan` ourselves.

### `s03_b03`
First try: start from $\arctan(x) = \arcsin(x/\sqrt{1+x^2})$, approximate $\arcsin(t)$ linearly, and add a denominator constant $c = \frac{\pi}{2} - 1$ to match the slope $f'(0)=1$. Watch the magnified error plot on the right: max error is $0.0133$, giving a floor error around $0.004$.

### `s03_b04`
While I was trying to refine $\arcsin$, Finnley solved the general template $\frac{ax}{b+\sqrt{c+x^2}}$ by matching three exact conditions: slope $1$ at zero, $\pi/4$ at one, and asymptote $\pi/2$. The error drops over six-fold to $0.0021$ — floor error $0.0007$.

### `s03_b05`
Finally, I found Inigo Quilez's famous approximation: $\frac{\pi^2 x}{4 + \sqrt{34 + (2\pi x)^2}}$. With tiny, memorable integer constants $4$ and $34$, the error drops to $0.001525$ — under $0.0005$ for `floor(x)`.

### `s03_b06`
As a fun bonus, numerical minimax search on the same family can push the error all the way down to $0.000431$ — though Inigo Quilez's formula wins hands down for elegance.

### `s03_b07`
Plugging IQ's formula into $\arctan(\cot(\pi x))$ cleanly solves Subquestion 1 with only allowed operators. Too bad it still blows up in Graphwar I!

---

## Chapter 4 — Eliminating Breakpoints (`s04_breakpoints_cot.py`)

### `s04_b01`
Why does our shiny new formula die at the very first integer? Let's look straight under the hood of Graphwar I.

### `s04_b02`
Fire the expression inside Graphwar I, and the moment the bullet reaches $x = -4$, it vanishes mid-air.

### `s04_b03`
Reading Graphwar I's actual Java source (`Function.java` and `Constants.java`) reveals the exact reason. Whenever a step's squared distance $\Delta x^2 + \Delta y^2$ exceeds $0.001$, Graphwar halves $\Delta x$. If $\Delta x$ shrinks below $10^{-5}$ and the step is still too long, it sets `endFunc = true` and kills the shot. Geometrically, that creates a hard slope ceiling of roughly $\sqrt{0.001}/10^{-5} \approx 3162$.

### `s04_b04`
To tame the poles of cotangent, rewrite $\cot(x) = \frac{\sin(2x)}{1-\cos(2x)}$ and add a tiny positive $\varepsilon$ to the denominator. Watch what happens as we dial $\varepsilon$ down: too large rounds off the corners; too small ($0.0001$) blasts past the $3162$ slope limit and dies in Graphwar I. Right around $\varepsilon = 0.0007$, the peak slope is $\approx 2868$ — slipping just beneath Graphwar I's ceiling! Meanwhile, Graphwar II's improved algorithm handles $\varepsilon$ all the way down to $10^{-11}$.

### `s04_b05`
Here it is actually running inside Graphwar I, firing $\lfloor 2\sin(x) \rfloor$ across the arena. Both subquestions solved! Except composing `floor(g(x))` means re-tuning $\varepsilon$ every time — and replacing $x$ five separate times. Could we do even better?

---

## Chapter 5 — The End? A Plot Twist (`s05_plot_twist.py`)

### `s05_b01`
Just when we thought the project was finished, a playful detour changed everything.

### `s05_b02`
Using $\arcsin(x) = \arctan(x/\sqrt{1-x^2})$, we instantly get approximations for every inverse trig function. Purely for fun, I plugged $\sin(x)$ into $\arcsin$ and fired this crisp triangle wave in Graphwar I.

### `s05_b03`
Finnley took one look at that triangle wave and realized immediately: it gives an entirely new floor function!

### `s05_b04`
Watch why. Take the cosine triangle wave $\arcsin(\cos(\pi x))$ — its slopes alternate between $+1$ and $-1$. Now multiply it by a smooth sign wave $\tanh(\frac{M}{2}\sin(\pi x))$. Every upward segment flips upside down into a perfect sawtooth that passes smoothly through zero at every integer — zero $\varepsilon$ tuning required! Add $x - 0.5$, and you get a rock-solid floor staircase.

### `s05_b05`
It worked stably in Graphwar I, but it was longer and repeated $x$ six times — until Finnley spotted one more trigonometric identity.

### `s05_b06`
Watch the expression collapse in two steps. First, the squared radical in the denominator is just $\cot^2(\pi x) = 1/\tan^2(\pi x)$ — down to five $x$'s. Second, since $\sin(\pi x) = \operatorname{sgn}(\sin(\pi x))\sqrt{1-\cos^2(\pi x)}$, the remaining radical in the numerator turns into $\operatorname{sgn}(\sin(\pi x))/\tan(\pi x)$. Multiplying the two sign terms gives a squared `tanh` factor that smoothly pinches every jump discontinuity to zero — collapsing the entire formula down to just four occurrences of $x$!

### `s05_b07`
Shorter, cleaner, accurate to $0.000485$, and rock-solid in both Graphwar I and Graphwar II. Now THAT is the normal-mode champion!

---

## Chapter 6 (DLC 1) — ODE Mode: `y'` and `y''` (`s06_dlc_ode.py`)

### `s06_b01`
Now for the DLCs — three completely different worlds for building `floor(x)`, starting with Graphwar's differential equation modes.

### `s06_b02`
In `y'` mode, Graphwar integrates your equation forward using fourth-order Runge-Kutta — and never terminates on steep slopes. Consider the Dirac delta composed with $\sin(\pi x)$: since $|\frac{d}{dx}\sin(\pi x)| = \pi$ at every integer root, $\pi\delta(\sin(\pi x))$ is a periodic train of unit spikes at every integer! Integrate a spike train, and you literally get the floor function!

### `s06_b03`
Swap in any smooth delta approximation — Gaussian, Lorentzian, hyperbolic secant squared, or a smooth rectangular box — and RK4 draws a razor-sharp staircase. Look at the Lorentzian version: `a/(sin(pix)^2+a^2)`. Just eighteen characters!

### `s06_b04`
And here are both the Gaussian and ultra-short Lorentzian formulas firing cleanly inside Graphwar I's `y'` mode.

### `s06_b05`
What about second-order `y''` mode? Simply differentiate the spike train into positive-negative dipoles: $y'' = \pi^2\cos(\pi x)\delta'(\sin\pi x)$. Integrating once recovers the spike train — plus whatever initial slope $\tan\theta$ you set with your launch angle! Tilt $\theta$ up or down, and the entire staircase tilts right along with it; aim flat at $\theta = 0^\circ$, and you get a level floor staircase.

---

## Chapter 7 (DLC 2) — Fixed-Point Iteration (`s07_dlc_fixed_points.py`)

### `s07_b01`
Can you build `floor(x)` with no divisions, no tangents, and no exponentials at all — just a single sine function?

### `s07_b02`
Consider the iterated map $f(u) = u - \sin u$. Its derivative $1 - \cos u$ vanishes at even multiples $2k\pi$, making them superattracting fixed points with blazing cubic convergence $d_{k+1} \approx d_k^3/6$. Meanwhile, odd multiples $(2k-1)\pi$ have slope $2$ and repel every nearby point straight toward the nearest $2k\pi$.

### `s07_b03`
Rescale to unit steps with $g_M(x) = \frac{1}{2\pi}f^M(2\pi(x - \frac{1}{2}))$, and watch the wave flatten iteration by iteration! Everywhere off the integers, it snaps onto $\lfloor x \rfloor$; right on each integer, the repelling fixed points stay pinned at half-integers $\lfloor x \rfloor - \frac{1}{2}$. The catch? Every iteration doubles the formula's length, exploding past a thousand characters by $M = 6$ — mathematically gorgeous, practically too huge for Graphwar.

---

## Chapter 8 (DLC 3) — Rademacher Binary Series (`s08_dlc_rademacher.py`)

### `s08_b01`
Our final DLC takes inspiration from computer science: representing every integer in binary!

### `s08_b02`
Using smooth Rademacher square waves $t_k(x)$ of amplitude $2^k$ and period $2^{k+1}$, each wave encodes a single binary bit. Stack just $t_0$, $t_1$, and $t_2$, and their sum snaps together into a staircase from $0$ to $7$. Using six terms ($k = 0$ through $5$) shifted by $32$ covers $[-32, 32)$ — the entire Graphwar battlefield!

### `s08_b03`
But there's a subtle trap. If every term uses the same exponent constant $M$, then at power-of-two boundaries like $x = 0$, the larger bit flips slowly while smaller bits flip fast — creating massive, unignorable spikes! Multiply each exponent by $2^k$, and both the jump height and the transition slope scale by $2^k$, keeping the transition width $L$ identical across every single bit. The opposing transitions cancel cleanly, and the spikes vanish!

### `s08_b04`
Look at the in-game difference: giant spikes across the screen before scaling by $2^k$, versus razor-sharp staircases in both Graphwar I and Graphwar II once $2^k$ is added!

---

## Chapter 9 — Grand Comparison & Outro (`s09_outro_summary.py`)

### `s09_b01`
From sixty-term Fourier waves to Finnley's Discord hacks, Inigo Quilez's arctangent, algebraic collapses, Dirac delta RK4 integrators, cubic fixed points, and binary Rademacher bits — every single construction reveals a different side of mathematics hiding behind one tiny step function.

### `s09_b02`
For real matches, two champions stand out: our simplified four-$x$ `tanh²/tan` formula in normal mode, and the eighteen-character Lorentzian spike train in `y'` ODE mode.

### `s09_b03`
Huge thanks to Finnley, Inigo Quilez, and the Graphwar Discord community for making this rabbit hole so much fun. Thanks for watching!
