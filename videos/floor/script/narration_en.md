# Narration Script (Pure English, Cue-Indexed for Standalone SRT, Manim LaTeX Subtitles & TTS)

> The cue IDs match `subtitles/en.json` and the scene blocks in `src/scenes/`.
> This transcript uses `text` for the English SRT. `spoken` controls TTS pronunciation.
> `tex` and `zh` provide the English and Chinese overlays.

---

## Chapter 1: The Challenge (`s01_intro.py`)

- **`s01_01`**: How do you build the floor function, a staircase full of sharp vertical jumps,
- **`s01_02`**: using nothing but smooth elementary functions like sine, cosine, and exponentials?
- **`s01_03`**: This question comes from a wonderful little artillery game called Graphwar.
- **`s01_04`**: The battlefield is a Cartesian plane spanning from -25 to 25 horizontally, and roughly -15 to 15 vertically.
- **`s01_05`**: Your soldier stands on the left, your enemy stands on the right, and scattered between you are solid circular obstacles.
- **`s01_06`**: To fire a shot, you type in a mathematical function y = f(x).
- **`s01_07`**: Graphwar automatically shifts your curve vertically so that it starts right at your soldier's position (x0, y0),
- **`s01_08`**: and traces the bullet strictly from left to right.
- **`s01_09`**: If your curve hits an obstacle, the shot explodes on impact and stops right there.
- **`s01_10`**: So you adjust your formula to weave cleanly around every obstacle and strike the target on the other side.
- **`s01_11`**: Here is the constraint that makes floor(x) so interesting.
- **`s01_12`**: Graphwar only gives you thirteen basic operators: arithmetic, powers, square roots, logarithms, absolute value, sin, cos, tan, and exp.
- **`s01_13`**: There is no floor, no modulo, no inverse trig functions like arctan or arcsin, no sign function, and no piecewise if-statements.
- **`s01_14`**: Moreover, the exact floor function has jump discontinuities at every integer,
- **`s01_15`**: breakpoints that Graphwar's numerical plotter simply cannot step across.
- **`s01_16`**: So we aren't looking for zero error; we're looking for a great approximation, which splits cleanly into two subquestions.
- **`s01_17`**: First: how can we approximate floor(x) using only Graphwar's allowed operators?
- **`s01_18`**: And second: how do we process that formula so it actually runs inside Graphwar without dying at the integers?

---

## Chapter 2: Trivial Solutions and Community Rescue (`s02_trivial_finnley.py`)

- **`s02_01`**: Two textbook approaches immediately come to mind, and both naturally avoid discontinuous breakpoints.
- **`s02_02`**: The first is the Fourier series of the sawtooth wave, added to x - 1/2.
- **`s02_03`**: With just N = 1 sine term, we only get a gentle wavy diagonal.
- **`s02_04`**: As we add more harmonics, going from N = 3 to 10, 25, and all the way up to 60,
- **`s02_05`**: the flat treads slowly take shape, but convergence is painfully slow.
- **`s02_06`**: Even after summing sixty sine waves, points away from the integers still carry an error of about 0.02.
- **`s02_07`**: Worse still, zoom in near x = 1 and you see the Gibbs phenomenon:
- **`s02_08`**: near every integer jump, the curve stubbornly overshoots and rings. That error never vanishes no matter how large N becomes.
- **`s02_09`**: What about a second trivial idea? Take a steep logistic sigmoid s(x) = 1 / (1 + e^(-Mx)).
- **`s02_10`**: For large M, it behaves like a smooth unit step at zero.
- **`s02_11`**: Since Graphwar's horizontal range is [-25, 25), we can just shift and add fifty-one of these steps together.
- **`s02_12`**: Away from the jumps, turning up M makes the steps as sharp and accurate as we like, while still running smoothly in Graphwar.
- **`s02_13`**: There's just one fatal catch: typing all fifty-one exponentials produces a monster over a thousand characters long.
- **`s02_14`**: After those initial attempts hit a wall, I asked the official Graphwar Discord server for help.
- **`s02_15`**: Within hours, a member named Finnley came back with two remarkably clever answers.
- **`s02_16`**: His first formula uses steep periodic sigmoids driven by sin(pi x) to switch between two shifted sine-squared curves, plus a small harmonic correction.
- **`s02_17`**: At distance at least 0.05 from any integer, its maximum error peaks at just about 0.006.
- **`s02_18`**: Then, just two hours later, he improved it by feeding tan into the sigmoids and blending two shifted branches,
- **`s02_19`**: cutting the peak error in half to about 0.003 over that same range, while still firing cleanly in Graphwar.
- **`s02_20`**: Both answers are vastly shorter than our trivial tries, yet they still feel a little mysterious. Is there a more direct mathematical path?

---

## Chapter 3: The Arctangent Breakthrough (`s03_arctan_evolution.py`)

- **`s03_01`**: Let's try a completely different route: consider the composition arctan(cot(x)).
- **`s03_02`**: Start with cot(pi x) = 1 / tan(pi x), a periodic curve that drops from +infinity to -infinity on every unit interval.
- **`s03_03`**: Now apply arctan. Since arctan undoes tan up to a constant phase shift, it straightens every curved branch into a perfectly linear sawtooth.
- **`s03_04`**: Dividing by pi scales the slope to exactly -1: on each interval (k, k+1), it equals -x + 1/2 + k.
- **`s03_05`**: Add x - 1/2, and the -x and +1/2 cancel out completely, leaving the exact floor function everywhere away from the integers.
- **`s03_06`**: That would solve Subquestion 1 in a single line, except Graphwar doesn't have arctan.
- **`s03_07`**: So our problem boils down to something much simpler: find a compact, accurate approximation of arctan(x).
- **`s03_08`**: First try: recall the exact identity arctan(x) = arcsin(x / sqrt(1 + x^2)).
- **`s03_09`**: If we roughly replace arcsin(t) with (pi/2) t, we get the right horizontal asymptotes +/- pi/2, but the wrong slope at zero.
- **`s03_10`**: Adding a constant c to the denominator and requiring f'(0) = 1 fixes c = pi/2 - 1.
- **`s03_11`**: Let's plot both the curve and its magnified error f(u) - arctan(u) side by side.
- **`s03_12`**: The maximum arctan error is 0.0133, which translates to a floor error of about 0.004 away from integers.
- **`s03_13`**: Next, Finnley generalized that template to ax / (b + sqrt(c + x^2)) with three free parameters.
- **`s03_14`**: Matching three exact facts (f'(0) = 1, f(1) = pi/4, and the limit pi/2 at infinity) uniquely determines a, b ≈ 0.620, and c ≈ 0.903.
- **`s03_15`**: Watch the error wave shrink by more than six-fold, bringing the arctan error down to 0.0021 and the floor error to about 0.0007.
- **`s03_16`**: Finally, searching online turned up a gem on Inigo Quilez's website: pi^2 x / (4 + sqrt(34 + (2 pi x)^2)).
- **`s03_17`**: Using just two tiny integers, 4 and 34, the maximum error drops even further to 0.001525, under 0.0005 for floor(x).
- **`s03_18`**: As a small bonus, a numerical minimax search on the same family can squeeze the error all the way down to 0.000431,
- **`s03_19`**: though Inigo Quilez's formula easily wins for simplicity and elegance.
- **`s03_20`**: Plugging cot(pi x) into Inigo Quilez's formula solves Subquestion 1 cleanly. Now let's see what happens when we actually fire it in Graphwar I.

---

## Chapter 4: Breakpoints and Continuous Cotangent (`s04_breakpoints_cot.py`)

- **`s04_01`**: We type our brand-new formula into Graphwar I and hit Fire...
- **`s04_02`**: and the bullet vanishes mid-air the instant it hits the very first integer!
- **`s04_03`**: To see why, let's look directly inside Graphwar I's Java source code.
- **`s04_04`**: To trace a curve smoothly, Graphwar starts with a horizontal step delta x = 0.01 and checks the squared distance between samples, (delta x)^2 + (delta y)^2.
- **`s04_05`**: Whenever that squared distance exceeds 0.001, it repeatedly halves delta x and recomputes the next point.
- **`s04_06`**: But if dx shrinks all the way down to 10^-5 and the step is still too large, Graphwar sets endFunc = true in normal mode and stops the shot.
- **`s04_07`**: For a straight line, ten halvings bring delta x just under that limit, imposing a steepest drawable slope of roughly 3,200.
- **`s04_08`**: Our staircase, however, jumps by nearly a full unit across every integer, so even the tiniest allowed step blows straight past that threshold.
- **`s04_09`**: How do we tame cot(x) without breaking it away from integers? Start from the half-angle identity cot(x) = sin(2x) / (1 - cos(2x)).
- **`s04_10`**: Now add a tiny positive constant epsilon to the denominator.
- **`s04_11`**: Away from integers, 1 - cos(2 pi x) is far larger than epsilon, so the curve barely changes.
- **`s04_12`**: Right at each integer, the denominator stays at epsilon, so the curve crosses cleanly through zero while each infinite pole softens into a smooth finite peak.
- **`s04_13`**: Watch the trade-off as we dial epsilon down: at 0.25 the steps are rounded; at 0.02 they sharpen nicely.
- **`s04_14`**: At epsilon = 0.0001, the integer slope climbs past 20,000, blowing right through that ceiling and stopping the shot in Graphwar I.
- **`s04_15`**: At epsilon = 0.0007, the slope drops near 2,900, slipping safely under Graphwar I's cutoff, while Graphwar II's sampler handles epsilon down to 10^-11.
- **`s04_16`**: Here it is running live inside Graphwar I, firing floor(2 sin(x)) cleanly across the arena.
- **`s04_17`**: With that, both subquestions are solved. Still, composing floor(g(x)) often means retuning epsilon and replacing x in five separate places.

---

## Chapter 5: The End? Plot Twist and Collapse to Four x's (`s05_plot_twist.py`)

- **`s05_01`**: Just when it looked like the problem was finished, a playful detour changed everything.
- **`s05_02`**: Using the identity arcsin(x) = arctan(x / sqrt(1 - x^2)), our Inigo Quilez formula instantly gives an approximation for arcsin too.
- **`s05_03`**: Purely for fun, I plugged sin(x) into that arcsin approximation and fired this crisp triangle wave in Graphwar I.
- **`s05_04`**: Finnley took one look at that screenshot and realized immediately that it yields a brand-new floor construction.
- **`s05_05`**: Here is the geometric idea. Swap sin for cos to get phi(pi x) approx arcsin(cos(pi x)), then divide by pi for a triangle wave alternating cleanly between slope -1 and +1.
- **`s05_06`**: On every interval where sin(pi x) is positive, phi already slopes downward like our desired sawtooth.
- **`s05_07`**: Where sin(pi x) is negative, it slopes upward, with the exact opposite sign.
- **`s05_08`**: So multiply by a smooth sign wave: tanh((M/2) sin(pi x)) = 1 - 2 / (1 + e^(M sin(pi x))).
- **`s05_09`**: Every upward leg flips upside down into a continuous sawtooth that glides smoothly through zero at every integer, with no epsilon tuning needed.
- **`s05_10`**: Add x - 1/2, and our staircase snaps into place, effortlessly composing even floor(2 sin x) in Graphwar I with no epsilon tuning.
- **`s05_11`**: The only drawback: written out directly, the expression was longer and contained x six separate times.
- **`s05_12`**: Then Finnley spotted two trig identities that collapsed the entire expression.
- **`s05_13`**: First, inside the bottom square root, cos^2 / (1 - cos^2) is simply cot^2(pi x) = 1 / tan^2(pi x). That drops us from six x's down to five.
- **`s05_14`**: Second, since sin(pi x) equals sgn(sin(pi x)) times sqrt(1 - cos^2(pi x)), the remaining radical in the numerator simplifies to sgn(sin(pi x)) / tan(pi x).
- **`s05_15`**: Replacing sgn(sin(pi x)) with that same smooth tanh factor squares the numerator and pulls tan(pi x) cleanly into the denominator,
- **`s05_16`**: leaving just four occurrences of x, with no epsilon tuning at all. Set M = 500, stay at least 0.01 away from each integer, and the error stays under 0.0005.
- **`s05_17`**: And here it is firing cleanly in both Graphwar I and Graphwar II: our undisputed normal-mode champion.

---

## Chapter 6: DLC 1 (Differential Equations, y' and y'') (`s06_dlc_ode.py`)

- **`s06_01`**: That wraps up normal mode, yet mathematics still offers three completely different ways to build floor(x).
- **`s06_02`**: First DLC: differential equations. Both games support y', while only Graphwar I adds y'', integrating your shot forward with 4th-order Runge-Kutta.
- **`s06_03`**: In y' mode, what is the derivative of a staircase? Zero everywhere between integers, and a unit Dirac delta spike at every integer.
- **`s06_04`**: Recall how the Dirac delta composes with a function psi(x) whose roots are all simple: it places a spike at every root r, weighted by 1 / |psi'(r)|.
- **`s06_05`**: Set psi(x) = sin(pi x). Its roots are all integers k, where |psi'(k)| = pi, so multiplying by pi gives a unit spike at every integer.
- **`s06_06`**: Integrate from x0, and every time the bullet crosses an integer, y jumps up by 1, reproducing floor(x) up to the starting vertical shift.
- **`s06_07`**: Replace each delta with any smooth, narrow kernel of unit area. First up, a Gaussian bell curve.
- **`s06_08`**: Swap in a Lorentzian kernel, and the entire floor equation shrinks to y' = a / (sin^2(pi x) + a^2): just an 18-character template, where setting a = 0.01 fires straight across the map.
- **`s06_09`**: Hyperbolic secant squared and a smooth rectangular box work just as cleanly.
- **`s06_10`**: Look back at Function.java: that steepness cutoff only fires in normal mode, leaving ODE mode free to integrate both kernels into razor-sharp staircases in Graphwar I.
- **`s06_11`**: What about second-order y'' mode? Simply differentiate the spike train into positive-negative dipoles: y'' = pi^2 cos(pi x) delta'(sin(pi x)).
- **`s06_12`**: Integrating once recovers our spike train, plus the initial slope tan(theta) set by your launch angle.
- **`s06_13`**: Aim upward or downward, and the entire staircase tilts by tan(theta); aim flat at 0 degrees, and a level floor staircase reappears.

---

## Chapter 7: DLC 2 (Fixed-Point Iteration) (`s07_dlc_fixed_points.py`)

- **`s07_01`**: Second DLC: what if we ban divisions, tangents, and exponentials altogether, and use only a single sine function?
- **`s07_02`**: Look at the iterated map f(u) = u - sin(u), whose derivative is 1 - cos(u).
- **`s07_03`**: At even multiples 2k pi, the slope is zero. That makes them superattracting fixed points with fast cubic convergence d_{k+1} ≈ d_k^3 / 6.
- **`s07_04`**: At odd multiples (2k - 1) pi, the slope is 2. Those are repelling fixed points that push every nearby point away toward the nearest 2k pi.
- **`s07_05`**: Rescale to unit steps with g_M(x) = f^(∘M)(2 pi (x - 1/2)) / (2 pi) and watch iteration after iteration flatten the curve onto floor(x).
- **`s07_06`**: Right at each integer, the starting value hits a repelling fixed point and never moves, staying pinned at half-integers floor(x) - 1/2.
- **`s07_07`**: The catch is purely practical: nesting f inside itself nearly doubles the formula's length every step, reaching almost 1,300 characters by M = 6.

---

## Chapter 8: DLC 3 (Rademacher Binary Waves) (`s08_dlc_rademacher.py`)

- **`s08_01`**: Our final DLC borrows an idea straight from computer science: representing integers in binary.
- **`s08_02`**: Using smooth Rademacher square waves t_k(x) of height 2^k and period 2^(k+1), each term encodes a single binary bit.
- **`s08_03`**: Start with the 1-bit wave t_0, add the 2-bit wave t_1, and add the 4-bit wave t_2. Inside every step from 0 through 7, their sum snaps right onto floor(x).
- **`s08_04`**: With just six terms (k = 0 to 5) shifted by 32, we cover [-32, 32), the entire Graphwar battlefield.
- **`s08_05`**: Wait: look closely at the exponent. Why does t_k have an extra factor of 2^k multiplying M?
- **`s08_06`**: Try leaving it out. At x = 0, the 32-bit jumps up while the five smaller bits drop down, producing massive spikes across the graph.
- **`s08_07`**: Why? Without 2^k, higher bits transition 2^k times more slowly, so their wide upward rise fails to cancel the narrow downward drops of smaller bits.
- **`s08_08`**: Multiply each exponent by 2^k, and both the jump height and center slope magnitude scale by 2^k, giving every bit the exact same local transition width.
- **`s08_09`**: Watch the carry from 3 to 4: the lower bits drop by 1 and 2 while the third rises by 4, cancelling to first order into a single unit step and firing crisp staircases in both Graphwar I and Graphwar II.

---

## Chapter 9: Grand Comparison and Outro (`s09_outro_summary.py`)

- **`s09_01`**: One simple staircase, eight wildly different mathematical worlds: from Fourier waves and Inigo Quilez's arctan to Dirac deltas, cubic fixed points, and binary bits.
- **`s09_02`**: If you actually want to fire floor(x) in a match, two champions stand above the rest: in normal mode, our four-x formula, and in first-order mode, the Lorentzian with a = 0.01.
- **`s09_03`**: Huge thanks to Finnley, Inigo Quilez, and the Graphwar Discord community for making this journey so much fun. Thanks for watching!
