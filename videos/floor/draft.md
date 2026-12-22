# Graphwar `floor` construction

This article focuses on how to construct approximations of $\lfloor x \rfloor$ in Graphwar. The reason we look for approximations rather than zero error is that $\lfloor x \rfloor$ has jump discontinuities at every integer $x\in\mathbb{Z}$ that Graphwar's normal-mode plotter cannot step across.

Throughout this write-up, the Graphwar I examples and source-code details refer to Graphwar I's `optimize/Function` branch. Graphwar II also supports ordinary (`y`) functions and first-order (`y'`) ODE mode, whereas second-order (`y''`) ODE mode and its launch-angle examples belong to Graphwar I.

In fact, the problem splits naturally into two subquestions:

1. How to construct an approximation of $\lfloor x \rfloor$ using only the operators available in Graphwar, without worrying yet about whether it can run in-game.

2. How to process that function (if needed) so the resulting shot actually flies across the Graphwar battlefield without terminating at the integers.

## Content

- [Graphwar `floor` construction](#graphwar-floor-construction)
  - [Content](#content)
  - [Prerequisites](#prerequisites)
  - [Trivial solutions](#trivial-solutions)
  - [The answers from Finnley](#the-answers-from-finnley)
  - [Arctangent](#arctangent)
    - [Approximation](#approximation)
      - [1st try](#1st-try)
      - [2nd try](#2nd-try)
      - [3rd try](#3rd-try)
    - [Eliminate breakpoints](#eliminate-breakpoints)
      - [Continuous cotangent](#continuous-cotangent)
  - [The End?](#the-end)
  - [DLC](#dlc)
    - [ODE Mode](#ode-mode)
      - [`y'` mode](#y-mode)
      - [`y''` mode](#y-mode-1)
    - [Fixed points](#fixed-points)
    - [Rademacher function series](#rademacher-function-series)

## Prerequisites

Graphwar allows, and only allows, the following operators:

$$
\begin{cases}
\square+\square\\
\square-\square\\
\square\times\square\\
\frac\square\square\\
\square^\square\\
\sqrt\square\\
\ln\square\\
\log\square\\
|\square|\\
\sin\square\\
\cos\square\\
\tan\square\\
\exp\square
\end{cases}
$$

Their syntaxes are:

```
()+()
()-()
()*()
()/()
()^()
sqrt()
ln()
log()
abs()
sin() or sen()
cos()
tan() or tg()
exp()
```

## Trivial solutions

Notice that a truncated Fourier series can be used to approximate $\lfloor x \rfloor$:

$$
\lfloor x\rfloor\approx x-\frac{1}{2}+\frac{1}{\pi}\sum_{n=1}^N\frac{\sin(2n\pi x)}{n}
$$

Or, we can approximate it with the sum of shifted sigmoid (step) functions. Since the $x$-axis range of Graphwar is $[-25,25)$, we get the following 51-term construction:

$$
\lfloor x\rfloor\approx-26+\sum_{n=-25}^{25}s(x-n)
$$

where

$$
s(x)=\frac{1}{1+e^{-Mx}}
$$

and $M>0$ is a large number controlling the steepness.

Both of them have huge problems, even though they solve the 2nd subquestion naturally. To compare approximations consistently across this article, we measure the maximum absolute error on a dense grid covering $[n+d,\,n+1-d]$ for $n=-25,\ldots,24$ (10,001 evenly spaced points per interval, with $d=0.05$ unless noted otherwise).

The Fourier approximation converges so slowly that the precision is still poor after summing dozens of terms: even at $N=60$, the maximum error at distance $\ge 0.05$ from the integers is about $0.016656$. Moreover, no matter how large $N$ becomes, the Gibbs phenomenon persists near every integer jump, causing the curve to overshoot by roughly $9\%$ and ring without ever vanishing (for example, at $N=150$, the first peak past $x=1$ sits at $1+1/301$ with height $\approx 1.08949$).

The sum of sigmoid functions can indeed achieve high precision away from the jumps (at $M=100$, the error at distance $\ge 0.05$ is $0.006693$), but its expression is far too long to use in practice: writing all 51 terms out takes 1,051 characters, and the Fourier sum has the same practical problem.

## The answers from Finnley

After initial attempts failed, I sent this question to the official Discord server of Graphwar to ask for help. One of the members of the server, Finnley, gave two pretty nice answers:

$$
\lfloor x\rfloor\approx x-\left(\frac{\left(\sin\left(\frac{\pi x}{2}\right)\right)^{2}}{1+e^{-500\sin\left(\pi x\right)}}+\frac{\left(\sin\left(\frac{\pi\left(x-1\right)}{2}\right)\right)^{2}}{1+e^{500\sin\left(\pi x\right)}}+0.1\sin\left(2\pi x\right)\left(1+0.077\frac{\sin\left(3\pi x\right)}{\sin\left(\pi x\right)}\right)\right)
$$

and:

$$
\lfloor x\rfloor\approx x-\frac{1}{2}+\frac{2-\frac{4}{1+e^{-1.9\tan\left(\frac{\pi\left(x-\frac{1}{2}\right)}{2}\right)}}}{3+e^{-500\cos\left(\pi\left(x-\frac{1}{2}\right)\right)}}+\frac{2-\frac{4}{1+e^{-1.9\tan\left(\frac{\pi\left(x-\frac{3}{2}\right)}{2}\right)}}}{3+e^{500\cos\left(\pi\left(x-\frac{1}{2}\right)\right)}}
$$

In the first answer, the harmonic correction simplifies away from integers via $\frac{\sin(3t)}{\sin t}=1+2\cos(2t)$ (extended continuously to $x\in\mathbb{Z}$). Both formulas are vastly shorter than the trivial solutions while maintaining strong accuracy and solving the 2nd subquestion naturally: at distance $\ge 0.05$ from the integers, their maximum errors are about $0.006233$ and $0.003101$, dropping to $0.004280$ and $0.000538$ at distance $\ge 0.2$.

## Arctangent

My further attempts took a different path. Consider $\arctan(\cot(x))$, where $\cot(x)=\frac{1}{\tan(x)}$, and observe that it is a periodic function satisfying the following exact relation:

$$
\arctan(\cot(x))=-x+\frac{\pi}{2}+k\pi,\qquad x\in(k\pi,(k+1)\pi),\quad k\in\mathbb{Z}
$$

After a simple transformation, we get:

$$
\lfloor x \rfloor=x-\frac{1}{2}+\frac{1}{\pi}\arctan\left(\cot\left(\pi x\right)\right),\qquad x\notin\mathbb{Z}
$$

### Approximation

It seems that the 1st subquestion has been solved in a single line, except it is a pity that there are no inverse trigonometric functions in Graphwar. So we have to construct an approximation of $\arctan$.

#### 1st try

My first thought was the identity $\arctan(x)=\arcsin\!\left(\frac{x}{\sqrt{1+x^2}}\right)$.

Approximating $\arcsin(u)$ with $\frac{\pi}{2}u$, we get $\arctan(x)\approx\frac{\pi}{2}\frac{x}{\sqrt{1+x^2}}$. This matches the asymptotes $\pm\frac{\pi}{2}$, but its slope at zero is $\frac{\pi}{2}$ instead of $1$.

Adding an undetermined constant $c$ to the denominator gives

$$
f(x)=\frac{\pi}{2}\frac{x}{\sqrt{1+x^2}+c}
$$

Matching $\arctan'(0)=1$ requires $f'(0)=\frac{\pi/2}{1+c}=1$, which gives $c=\frac{\pi}{2}-1$.

So

$$
\arctan(x)\approx\frac{\pi}{2}\frac{x}{\sqrt{1+x^2}+\frac{\pi}{2}-1}
$$

The maximum absolute error is about $0.01329$ radians.

Substituting $\cot(\pi x)$ yields

$$
\lfloor x \rfloor \approx x-\frac{1}{2}+\frac{1}{2}\frac{\cot\left(\pi x\right)}{\sqrt{1+\cot\left(\pi x\right)^{2}}+\frac{\pi}{2}-1}
$$

Dividing by $\pi$, the maximum error for non-integer $x$ is about $0.00423$.

#### 2nd try

While I was stuck on $\arctan(x)=\arcsin\!\left(\frac{x}{\sqrt{1+x^2}}\right)$ trying to refine the $\arcsin(x)$ approximation, Finnley found a better $\arctan(x)$ approximation:

Let $f(x)=\frac{ax}{b+\sqrt{c+x^2}}$.

Notice that $\arctan'(0)=1,\;\arctan(1)=\frac{\pi}{4},\;\lim_{x\to\infty}\arctan(x)=\frac{\pi}{2}$.

Solving the system obtained by enforcing these three conditions on $f(x)$ gives:

$$
\begin{cases}
a=\frac{\pi}{2}\\
b=\frac{12-\pi^2}{4(4-\pi)}\approx0.620\\
c=\frac{(6-\pi)^2(2-\pi)^2}{16(4-\pi)^2}\approx0.903
\end{cases}
$$

So we have:

$$
\arctan(x)\approx\frac{\pi}{2}\frac{x}{\sqrt{0.903+x^2}+0.62}
$$

The maximum error is about $0.00209$ with the exact parameters (and $0.00221$ with the rounded coefficients above).

So

$$
\lfloor x \rfloor \approx x-\frac{1}{2}+\frac{1}{2}\frac{\cot\left(\pi x\right)}{\sqrt{0.903+\cot\left(\pi x\right)^{2}}+0.62}
$$

The maximum error for non-integer $x$ is about $0.0007$.

#### 3rd try

Finally, I found an even cleaner approximation on [Inigo Quilez](https://iquilezles.org/)'s website:

$$
\arctan(x)\approx\frac{\pi^2x}{4+\sqrt{34+(2\pi x)^2}}
$$

The maximum error is about $0.001525$ radians.

Plugging in $\cot(\pi x)$, we get:

$$
\lfloor x \rfloor \approx x-\frac{1}{2}+\frac{\pi\cot\left(\pi x\right)}{4+\sqrt{34+(2\pi\cot\left(\pi x\right))^{2}}}
$$

The maximum error for non-integer $x$ drops to about $0.000485$. (A purely numerical fit in the same family can reduce the $\arctan$ error to $\approx 0.000431$ with $1.671702x/(0.668493+\sqrt{1+1.133225x^2})$, but I chose Quilez's 3rd approximation as the final result for the elegance of its tiny integers $4$ and $34$.)

### Eliminate breakpoints

The 1st subquestion has been solved, but the 2nd one hasn't. When fired in Graphwar I's normal mode, the expression above terminates as soon as it reaches an integer.

Looking inside Graphwar I's `Function.java`, the plotter starts with horizontal step $\Delta x = 0.01$ and checks the squared distance between consecutive samples, $(\Delta x)^2 + (\Delta y)^2$. Whenever that squared distance exceeds $0.001$, it repeatedly halves $\Delta x$ and retries; if the step is still too large once $\Delta x \le 10^{-5}$ (ten halvings, $h = 0.01/2^{10} = 0.000009765625$), normal mode sets `endFunc = true` and kills the shot. For a straight line of slope $m$, $h^2(1+m^2)\le 0.001$ imposes a ceiling of $|m| \lesssim 3238.17$. Across an integer, our staircase jumps by nearly a full unit, blowing straight past that threshold even at the smallest allowed step.

#### Continuous cotangent

Consider the half-angle identity:

$$
\cot(x)=\frac{\sin(2x)}{1-\cos(2x)}
$$

Adding a very small positive number $\varepsilon>0$ to the denominator gives:

$$
\cot(x)\approx\frac{\sin(2x)}{1-\cos(2x)+\varepsilon}
$$

With argument $\pi x$, this regularized cotangent crosses zero right at every integer, and replaces each infinite pole with a smooth finite peak of height $1/\sqrt{\varepsilon(2+\varepsilon)}$ on either side (first positive peak at $x = \arccos(1/(1+\varepsilon))/(2\pi)$). Replacing $\cot(\pi x)$ in the [3rd try](#3rd-try) formula lets us control the slope at the cost of a small amount of precision, eliminating the breakpoints so the shot survives in Graphwar:

$$
\lfloor x \rfloor \approx x-\frac{1}{2}+\frac{\pi\frac{\sin(2\pi x)}{1-\cos(2\pi x)+\varepsilon}}{4+\sqrt{34+\left(2\pi\frac{\sin(2\pi x)}{1-\cos(2\pi x)+\varepsilon}\right)^{2}}}
$$

At each integer, the slope of this full staircase is $1 + \frac{2\pi^2}{(4+\sqrt{34})\varepsilon}$: roughly $20{,}080$ when $\varepsilon=0.0001$ (stopping in Graphwar I), and about $2{,}869$ when $\varepsilon=0.0007$ (slipping safely under Graphwar I's cutoff, with a sampled error of $0.000895$ at $d=0.05$). In Graphwar II's normal-mode sampler (tested across seven half-integer starting positions in the [Graphwar II reconstruction](https://github.com/Cmd-GZ/graphwar2-rebuild/tree/3eae5c1a13f0c51c85e36d7f1b277b16ed86d396)), the improved algorithm handles $\varepsilon$ all the way down to $10^{-11}$, only breaking at $10^{-12}$ due to double-precision floating-point limits. In Graphwar I, however, $\varepsilon \approx 0.0007$ is close to the smallest usable value for a bare $\lfloor x \rfloor$; when composing with another function such as $\lfloor 2\sin(x) \rfloor$, $\varepsilon$ often has to be retuned (for example, to $\varepsilon=0.01$).

Finally, here is the expression of $\lfloor x \rfloor$ that can be entered directly into Graphwar I:

```text
x-0.5+(pisin(2pix)/(1-cos(2pix)+0.0007))/(4+sqrt(34+(2*pisin(2pix)/(1-cos(2pix)+0.0007))^2))
```

## The End?

In Graphwar I, composing the formula above with another function $g(x)$ can amplify the slope and force you to retune $\varepsilon$ all over again. Furthermore, $x$ appears $5$ times, so building a composite shot like $\lfloor \sin(x) \rfloor$ means replacing $x$ in five separate places. Is there a cleaner way to get an even better $\lfloor x \rfloor$ approximation?

Consider the relationship between $\arcsin$ and $\arctan$ (for $|x|<1$):

$$
\arcsin(x)=\arctan\left(\frac{x}{\sqrt{1-x^2}}\right)
$$

Replacing $x$ with $\frac{x}{\sqrt{1-x^2}}$ in the $\arctan$ approximation from [3rd try](#3rd-try), we get an $\arcsin$ approximation with the same $0.001525$ maximum error:

$$
\arcsin(x)\approx\frac{\pi^2\frac{x}{\sqrt{1-x^2}}}{4+\sqrt{34+\left(2\pi \frac{x}{\sqrt{1-x^2}}\right)^2}}
$$

The remaining inverse trigonometric approximations can be obtained in the same way.

After finding this construction, just for fun, I plugged $\sin(x)$ into it and fired this crisp triangle wave in Graphwar:

$$
\frac{\pi^2\frac{\sin(x)}{\sqrt{1-\sin^2(x)}}}{4+\sqrt{34+\left(2\pi \frac{\sin(x)}{\sqrt{1-\sin^2(x)}}\right)^2}}\approx\arcsin(\sin(x))=
\begin{cases}
x-2k\pi,&x\in[-\frac{\pi}{2}+2k\pi,\frac{\pi}{2}+2k\pi]\\
-x+\pi+2k\pi,&x\in[\frac{\pi}{2}+2k\pi,\frac{3\pi}{2}+2k\pi]
\end{cases}\\
k\in\mathbb{Z}
$$

Finnley realized immediately that it can also be used to build another $\lfloor x \rfloor$ approximation (taking the limiting values of the $\arctan$ approximation at the triangle corners).

Consider the shifted form and call it $\phi(x)$:

$$
\phi(x)=\frac{\pi^2\frac{\cos(x)}{\sqrt{1-\cos^2(x)}}}{4+\sqrt{34+\left(2\pi \frac{\cos(x)}{\sqrt{1-\cos^2(x)}}\right)^2}}\approx\arcsin(\cos(x))=
\begin{cases}
x+\frac{\pi}{2}-2k\pi,&x\in[-\pi+2k\pi,2k\pi]\\
-x+\frac{\pi}{2}+2k\pi,&x\in[2k\pi,\pi+2k\pi]
\end{cases}\\
k\in\mathbb{Z}
$$

Setting the argument to $\pi x$ and dividing by $\pi$, the exact triangle wave $\frac{1}{\pi}\arcsin(\cos(\pi x))$ alternates cleanly between slopes $-1$ and $+1$. Observe that for $x\ne k\pi$, multiplying by $\text{sgn}(\sin(x))$ flips every upward leg downward:

$$
\arcsin(\cos(x))\text{sgn}(\sin(x))=
\begin{cases}
-x-\frac{\pi}{2}+2k\pi,&x\in(-\pi+2k\pi,2k\pi)\\
-x+\frac{\pi}{2}+2k\pi,&x\in(2k\pi,\pi+2k\pi)
\end{cases}
=-x+\frac{\pi}{2}+k\pi,\quad x\in(k\pi,(k+1)\pi)
=\arctan(\cot(x))
$$

where

$$
\text{sgn}(x)=
\begin{cases}-1,&x\lt 0\\
0,&x=0\\
1,&x\gt 0
\end{cases}
$$

By [Arctangent](#arctangent), we get

$$
\lfloor x \rfloor=x-\frac{1}{2}+\frac{1}{\pi}\arcsin(\cos(\pi x))\text{sgn}(\sin(\pi x)),\qquad x\notin\mathbb{Z}
$$

A continuous approximation of $\text{sgn}(x)$ that also eliminates the integer breakpoints is:

$$
\text{sgn}(x)\approx\tanh\left(\frac{M}{2}x\right)=1-\frac{2}{1+e^{Mx}}
$$

where $M>0$ is a large number.

Combining them gives:

$$
\lfloor x\rfloor\approx x-\frac{1}{2}+\frac{1}{\pi}\phi(\pi x)\tanh\left(\frac{M}{2}\sin(\pi x)\right)=x-0.5+\frac{\frac{\pi\cos\left(\pi x\right)}{\sqrt{1-\cos^{2}\left(\pi x\right)}}\left(1-\frac{2}{1+e^{M\sin\left(\pi x\right)}}\right)}{4+\sqrt{34+\left(\frac{2\pi\cos\left(\pi x\right)}{\sqrt{1-\cos^{2}\left(\pi x\right)}}\right)^{2}}}
$$

Now, with no $\varepsilon$ tuning at all, we obtain a remarkably stable approximation that works directly in Graphwar I and composes cleanly on examples like $\lfloor 2\sin(x) \rfloor$ at $M=500$ (though an extremely steep inner function such as $12\sin(x)$ can still trip Graphwar I's slope cutoff).

However, written out directly, it is longer than the [3rd try](#3rd-try) formula and $x$ appears $6$ times.

Notice that

$$
\cot^2(\pi x)=\frac{1}{\tan^2(\pi x)}=\left(\frac{\cos(\pi x)}{\sqrt{1-\cos^2(\pi x)}}\right)^2
$$

Substituting this inside the square root gives

$$
x-0.5+\frac{\frac{\pi\cos\left(\pi x\right)}{\sqrt{1-\cos^2\left(\pi x\right)}}\left(1-\frac{2}{1+e^{M\sin\left(\pi x\right)}}\right)}{4+\sqrt{34+\left(\frac{2\pi}{\tan(\pi x)}\right)^{2}}}
$$

A natural next question is: what about the remaining $\frac{\cos\left(\pi x\right)}{\sqrt{1-\cos^2\left(\pi x\right)}}$ in the numerator?

Clearly,

$$
\sin(x)=
\begin{cases}
\sqrt{1-\cos^2(x)},&\sin(x)\ge0\\
-\sqrt{1-\cos^2(x)},&\sin(x)\le0
\end{cases}
$$

so

$$
\sin(x)=\text{sgn}(\sin(x))\sqrt{1-\cos^2(x)}
$$

Therefore

$$
\cot(\pi x)=\frac{1}{\tan(\pi x)}=\frac{\cos(\pi x)}{\sin(\pi x)}=\frac{\cos(\pi x)}{\text{sgn}(\sin(\pi x))\sqrt{1-\cos^2(\pi x)}}
$$

That is,

$$
\frac{\cos\left(\pi x\right)}{\sqrt{1-\cos^2\left(\pi x\right)}}=\frac{\text{sgn}(\sin(\pi x))}{\tan(\pi x)}\approx\frac{1-\frac{2}{1+e^{M\sin\left(\pi x\right)}}}{\tan(\pi x)}
$$

Replacing this factor squares the smooth $\tanh$ term in the numerator and moves $\tan(\pi x)$ cleanly into the denominator:

$$
\lfloor x\rfloor\approx x-0.5+\frac{\pi\left(1-\frac{2}{1+e^{M\sin\left(\pi x\right)}}\right)^{2}}{\tan(\pi x)\left(4+\sqrt{34+\left(\frac{2\pi}{\tan(\pi x)}\right)^{2}}\right)}
$$

which is shorter than the [3rd try](#3rd-try) continuous-cotangent formula and contains only $4$ occurrences of $x$ instead of $5$.

---

Here is the 77-character ready-to-fire Graphwar input with $M=500$ (since Graphwar I requires a concrete numeric value in place of $M$):

```text
x-0.5+(pi(1-2/(1+e^(500sin(pix))))^2)/(tan(pix)(4+sqrt(34+(2pi/tan(pix))^2)))
```

With $M=500$ and distance at least $0.01$ from every integer, its sampled maximum error is about $0.000485$. Right at an exact integer, the literal expression produces `0/0` (`NaN`), while its continuous extension equals $x - \frac{1}{2}$ (and near a jump, such as $x=0.001$, the smooth transition sits around $-0.2844$). Just like the single-sign version, it handles $\lfloor 2\sin(x) \rfloor$ cleanly in Graphwar I without tuning $\varepsilon$, while a much steeper inner curve like $12\sin(x)$ can still stop early.

## DLC

### ODE Mode

Both Graphwar I and Graphwar II support first-order (`y'`) differential equation mode, while Graphwar I also adds second-order (`y''`) mode, integrating the shot forward with fourth-order Runge-Kutta. Crucially, in Graphwar I's `Function.java`, the normal-mode steepness cutoff (`endFunc = true`) is skipped in ODE mode, allowing sharp staircases to pass cleanly (subject only to map bounds, step limits, invalid values, and numerical accuracy).

#### `y'` mode

Consider the Dirac delta distribution $\delta(x)$ with the following properties:

$$
\begin{gather*}
\int_{\mathbb{R}}\delta(x)\varphi(x)\,dx=\varphi(0)\\
\delta(ax)=\frac{1}{|a|}\delta(x)\\
\delta(\psi(x))=\sum_{\psi(r)=0}\frac{\delta(x-r)}{|\psi'(r)|}
\end{gather*}
$$

where $\varphi$ is a test function, $a\ne 0$, and $\psi$ is smooth with only simple roots ($\psi'(r)\ne 0$ whenever $\psi(r)=0$).

Let $\psi(x)=\sin(\pi x)$. Its roots are $r=k\in\mathbb{Z}$, with $\psi'(k)=\pi\cos(k\pi)=(-1)^k\pi$, so $|\psi'(k)|=\pi$.

Thus:

$$
\delta(\sin(\pi x))=\sum_{k}\frac{\delta(x-k)}{|\psi'(k)|}=\frac{1}{\pi}\sum_{k}\delta(x-k)
\qquad\Longrightarrow\qquad
\pi\ \delta(\sin(\pi x))=\sum_{k}\delta(x-k)
$$

Consider the IVP (the bullet only ever moves to the right, so we only need $x\ge x_0$):

$$
\begin{cases}
\dfrac{dy}{dx}=\pi\delta(\sin(\pi x))=\sum_{k}\delta(x-k)\\
y(x_0)=y_0
\end{cases}
$$

Integrating from $x_0\notin\mathbb{Z}$, and using $\int^{x}\delta(t-k)\,dt=H(x-k)$ with the right-continuous Heaviside step $H(0)=1$:

$$
y(x)=y_0+\int_{x_0}^{x}\sum_{k}\delta(t-k)\,dt=y_0+|\lbrace k\in\mathbb{Z}: x_0\lt k\le x\rbrace|
$$

The number of integers in $(x_0,x]$ is exactly $\lfloor x\rfloor-\lfloor x_0\rfloor$, hence

$$
y(x)=\lfloor x\rfloor+y_0-\lfloor x_0\rfloor
$$

This means that replacing $\delta$ with any smooth, narrow kernel of unit area immediately yields a floor approximation in `y'` mode. Note that the expressions below containing symbolic parameters ($a$ or $M$) are templates; substitute concrete positive numbers before firing them in Graphwar.

**Gaussian**

$$
\delta_a(x)=\frac{1}{a\sqrt{\pi}}e^{-(x/a)^2}
$$

$$
y'=\frac{\sqrt{\pi}}{a}e^{-\left(\frac{\sin\pi x}{a}\right)^2}
$$

```text
sqrt(pi)/a*e^(-((sin(pix)/a)^2))
```

**Lorentzian (Cauchy)**

$$
\delta_a(x)=\frac{a}{\pi(x^2+a^2)}
$$

$$
y'=\frac{a}{\sin^2\pi x+a^2}
$$

```text
a/(sin(pix)^2+a^2)
```

That template is just 18 characters long. Setting $a=0.01$ gives a 24-character ready-to-fire input in Graphwar I (or the algebraically equivalent 21-character form `1/(.01+100sin(pix)^2)`):

```text
0.01/(sin(pix)^2+0.01^2)
```

For any finite $a>0$, the exact step rise over one period is $\int_0^1\frac{a\,dx}{\sin^2(\pi x)+a^2}=\frac{1}{\sqrt{1+a^2}}$, which converges rapidly to $1$ as $a\to 0^+$ (for readability, the video animation plots the curves at $a=0.06$).

**$\text{sech}^2$**

$$
\delta_a(x)=\frac{1}{2a}\text{sech}^2\frac{x}{a}
$$

$$
y'=\frac{\pi}{2a}\text{sech}^2\left(\frac{\sin\pi x}{a}\right)
$$

```text
2*pi/a*e^(-2abs(sin(pix)/a))/(1+e^(-2abs(sin(pix)/a)))^2
```

**Rectangular (box)**

$$
\delta_a(x)=\frac{1}{2a}\mathbf{1}_{\lbrace|x|\lt a\rbrace}
$$

Building the periodic box directly in $x$ (for $0<a<\frac{1}{2}$, where $\cos(2\pi x)>\cos(2\pi a)$ selects an interval of width $2a$ around each integer) and smoothing the indicator with a sigmoid gives:

$$
y'=\frac{1}{2a}\cdot\frac{1}{1+e^{-M(\cos 2\pi x-\cos 2\pi a)}}
$$

```text
1/(2*a)/(1+e^(-M*(cos(2pix)-cos(2*pi*a))))
```

#### `y''` mode

For Graphwar I's second-order `y''` mode, the easiest approach is simply to differentiate the spike train above using the distributional derivative $\delta'(x)$.

Similarly, for $\delta'(x)$, we have the following properties (again for smooth $\psi$ with simple roots):

$$
\begin{gather*}
\int_{\mathbb{R}}\delta'(x)\varphi(x)\,dx=-\varphi'(0)\\
\delta'(ax)=\frac{1}{a|a|}\delta'(x)\\
\delta'(\psi(x))=\sum_{\psi(r)=0}\left(\frac{\delta'(x-r)}{\psi'(r)|\psi'(r)|}+\frac{\psi''(r)}{|\psi'(r)|^3}\delta(x-r)\right)
\end{gather*}
$$

(The extra $\psi''(r)$ term arises from differentiating $\delta(\psi(x))$, dividing locally by $\psi'(x)$, and applying $h(x)\delta'(x-r)=h(r)\delta'(x-r)-h'(r)\delta(x-r)$ with $h=1/\psi'$.)

Consider $\pi^2\cos(\pi x)\delta'(\sin\pi x)$. With $\psi(x)=\sin(\pi x)$, we have $\psi'(k)=(-1)^k\pi$ and $\psi''(k)=-\pi^2\sin(\pi k)=0$ at every integer, so only the first term survives:

$$
\delta'(\sin\pi x)=\sum_{k}\frac{\delta'(x-k)}{\psi'(k)|\psi'(k)|}=\sum_{k}\frac{\delta'(x-k)}{(-1)^k\pi^2}
$$

Also $\cos(\pi x)\delta'(x-k)=\cos(\pi k)\delta'(x-k)=(-1)^k\delta'(x-k)$, because by the product rule the extra term is $-\cos'(\pi k)\delta(x-k)=0$ since $\cos'(\pi k)=-\pi\sin(\pi k)=0$. Therefore

$$
\pi^2\cos(\pi x)\delta'(\sin\pi x)=\pi^2\sum_{k}\frac{(-1)^k\delta'(x-k)}{(-1)^k\pi^2}=\sum_{k}\delta'(x-k)
$$

Consider the horizontal-launch IVP:

$$
\begin{cases}
\frac{d^2y}{dx^2}=\pi^2\cos(\pi x)\delta'(\sin\pi x)\\
y(x_0)=y_0\\
y'(x_0)=0
\end{cases}
$$

Assuming $x_0\notin\mathbb{Z}$, integrating once gives:

$$
\frac{dy}{dx}=y'(x_0)+\int_{x_0}^{x}\pi^2\cos(\pi t)\delta'(\sin\pi t)\,dt
=0+\sum_{k}\delta(x-k)=\pi\delta(\sin(\pi x))
$$

Here $\int\delta'(t-k)\,dt=\delta(t-k)$, and $\delta(x_0-k)=0$ because $x_0\notin\mathbb{Z}$. Thus the IVP reduces directly to the `y'` mode IVP proved above.

Notice that the IVP above assumes $y'(x_0)=0$. More generally, if $\theta$ is the signed launch angle set by the player, then the initial slope is $\tan\theta$:

$$
y'(x)=\tan\theta+\sum_{k}\delta(x-k)
$$

so the entire staircase comes out tilted by $\tan\theta$:

$$
y(x)=y_0+\lfloor x\rfloor-\lfloor x_0\rfloor+(x-x_0)\tan\theta
$$

Differentiating any of the three smooth unit-area kernels below gives a usable $\delta'$ dipole; all of them satisfy $\int\delta'=0$, $\int x\,\delta'(x)\,dx=-1$, and scale as $a^{-2}$ (the video plots the Gaussian dipoles and tilted trajectories at $a=0.18$).

**Gaussian**

$$
\delta'_a(x)=-\frac{2u\ e^{-u^2}}{\sqrt{\pi}a^2},\qquad u=\frac{x}{a}
$$

$$
y''=-\frac{2\pi^2\cos(\pi x)\sin(\pi x)}{\sqrt{\pi}\ a^3}e^{-\left(\frac{\sin\pi x}{a}\right)^2}
$$

```text
-2sin(pix)*cos(pix)*pi^2/(sqrt(pi)*a^3)*e^(-((sin(pix)/a)^2))
```

**Lorentzian**

$$
\delta'_a(x)=-\frac{2u}{\pi a^2(1+u^2)^2},\qquad u=\frac{x}{a}
$$

$$
y''=-\frac{2\pi\cos(\pi x)\sin(\pi x)}{a^3\left(1+\left(\frac{\sin\pi x}{a}\right)^2\right)^2}
$$

```text
-2pi*sin(pix)*cos(pix)/(a^3*(1+(sin(pix)/a)^2)^2)
```

**$\text{sech}^2$**

$$
\delta'_a(x)=-\frac{\text{sech}^2u\ \tanh u}{a^2},\qquad u=\frac{x}{a}
$$

$$
y''=-\frac{\pi^2\cos(\pi x)}{a^2}\ \text{sech}^2\left(\frac{\sin\pi x}{a}\right)\tanh\left(\frac{\sin\pi x}{a}\right)
$$

```text
-pi^2*cos(pix)*(4/(e^(sin(pix)/a)+e^(-sin(pix)/a))^2)*(1-2/(1+e^(2sin(pix)/a)))/a^2
```

### Fixed points

Let $f(u)=u-\sin u$ and write $f^{\circ M}$ for $M\in\mathbb{N}$ successive applications of $f$. Consider:

$$
g_M(x)=\frac{1}{2\pi}f^{\circ M}\left(2\pi\left(x-\frac{1}{2}\right)\right)
$$

We have:

$$
\lim\limits_{M\to\infty}g_M(x)=
\begin{cases}
\lfloor x\rfloor, & x\notin \mathbb{Z}\\
\lfloor x\rfloor-\frac{1}{2}, & x\in \mathbb{Z}
\end{cases}
$$

The half-integer value at integers occurs because the initial point $2\pi\left(x-\frac12\right)=(2x-1)\pi$ lands directly on one of the repelling fixed points $(2m-1)\pi$ of $f$, where the iteration never moves.

However, the exponential growth of the expression length and the slower escape near integers make it impractical for Graphwar, since each iteration duplicates its input twice:

- $M=1$: `((2*pi*(x-0.5)-sin(2*pi*(x-0.5)))/(2*pi))`
- $M=2$: `(((2*pi*(x-0.5)-sin(2*pi*(x-0.5)))-sin((2*pi*(x-0.5)-sin(2*pi*(x-0.5)))))/(2*pi))`
- $M=3$: `((((2*pi*(x-0.5)-sin(2*pi*(x-0.5)))-sin((2*pi*(x-0.5)-sin(2*pi*(x-0.5)))))-sin(((2*pi*(x-0.5)-sin(2*pi*(x-0.5)))-sin((2*pi*(x-0.5)-sin(2*pi*(x-0.5)))))))/(2*pi))`
- ...

Counting those exact parentheses and explicit multiplication signs, the first six lengths are 41, 81, 161, 321, 641, and 1,281 characters (at $M=6$, the sampled error on $d\ge 0.05$ is already down to $\approx 7.8\times 10^{-12}$).

Away from the integers the iteration converges cubically, $d_{k+1}\approx d_k^3/6$; near an integer it first has to escape from the repelling fixed point, which takes $O\!\left(\log_2\frac{1}{\delta}\right)$ steps (where $\delta$ is the initial distance in $x$ from the integer), so a tolerance $\delta$ around the integers needs roughly $M\approx\log_2(1/\delta)+2$.

### Rademacher function series

This construction is essentially a binary variant of the second [Trivial solution](#trivial-solutions).

Let $r_k(x)=\text{sgn}\sin\frac{\pi x}{2^{k}}$ be the $k$-th Rademacher function, and let

$$
t_k(x)=\frac{2^{k}}{1+e^{M\cdot2^{k}\cdot\sin\left(\frac{\pi x}{2^{k}}\right)}}
$$

be a smooth approximation of $2^k\frac{1-r_k(x)}{2}$, where $M>0$ is a large number. Then, for $u\notin\mathbb{Z}$,

$$
\lfloor u\rfloor=\frac{2^{n+1}-1}{2}-\frac{1}{2}\sum_{k=0}^{n}2^{k}r_k(u),\qquad u\in[0,2^{n+1})
$$

so

$$
\lfloor x\rfloor\approx\sum_{k=0}^{n}t_k(x),\qquad x\in[0,2^{n+1})
$$

For Graphwar, since the range of $x$ is $[-25,25)$, we can take $n=5$ and shift by $32$ (moving the wrap-around jump outside the battlefield) to get:

$$
\lfloor x\rfloor\approx-32+\sum_{k=0}^{5}t_k(x+32),\qquad x\in[-32,32)
$$

```text
(1/(1+e^(M*sin(pi(x+32))))+2/(1+e^(2*M*sin(pi(x+32)/2)))+4/(1+e^(4*M*sin(pi(x+32)/4)))+8/(1+e^(8*M*sin(pi(x+32)/8)))+16/(1+e^(16*M*sin(pi(x+32)/16)))+32/(1+e^(32*M*sin(pi(x+32)/32))))-32
```

Notice that the coefficient in the exponent of $t_k(x)$ is $M\cdot 2^{k}$. Why? At each switching point $m=j\cdot 2^{k}$ ($j\in\mathbb{Z}$), differentiating gives:

$$
t_k'(m)=(-1)^{j+1}\frac{2^{k}\pi M}{4}
$$

Defining the local transition width as the jump height divided by the magnitude of the slope at its center,

$$
W_{\text{local}}=\frac{2^{k}}{|t_k'(m)|}=\frac{4}{\pi M}
$$

we see that without the extra $2^{k}$ factor, higher bits would transition $2^{k}$ times wider than lower bits, producing huge spikes whenever bits flip in opposite directions. With the $2^{k}$ factor, both jump height and center slope magnitude scale by $2^{k}$, keeping the local transition widths matched to first order across every bit. For example, across the binary carry $3\to 4$ (`011` $\to$ `100`), the lower two bits drop by $1$ and $2$ while the third rises by $4$, cancelling to first order into a single clean unit step ($-1-2+4=1$). On the shifted six-term formula at $M=60$, the sampled maximum error on $d\ge 0.05$ is about $0.000084$.
