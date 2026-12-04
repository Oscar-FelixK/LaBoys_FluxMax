# Flux-Weighted Maxwellian Distribution and Thermal Particle Dynamics

## 1. Introduction

This study investigates the dynamics of a particle confined within two interconnected circular urns. The influence of the thermal reflection probability $\alpha$ and the temperature difference on stationary velocity moments and pressure ratios is investigated numerically using Python. Reduced units with $m=k_B=r=1$ are used throughout.

## 2. Task 1 – Reflection mechanisms

For thermal reflections, the outgoing velocity is sampled from the flux-weighted Maxwellian distribution:

$$
f_{\mathrm{surf}}(v_n,v_t)\propto v_n\exp\left(-\frac{v_n^2+v_t^2}{2k_BT}\right).
$$

The normal component is sampled from a Rayleigh distribution and the tangential component from a normal distribution, both with scale parameter $\sqrt{k_BT}$. Using the inward unit normal $\vec n$ and perpendicular unit tangent $\vec t$, the reflected velocity is

$$
\vec v_{\mathrm{reflected}}=v_n\vec n+v_t\vec t.
$$

For specular reflections, the normal component is reversed while the tangential component remains unchanged:

$$
\vec v_{\mathrm{reflected}}=\vec v-2(\vec v\cdot\vec n)\vec n.
$$

The thermal reflection function is tested using 10,000 samples at $T=1$. The theoretical reference values are

$$
\langle s\rangle_{\mathrm{surf}}=\sqrt{\frac{8k_BT}{\pi}}\approx1.5958,
\qquad \langle s^2\rangle_{\mathrm{surf}}=3k_BT=3.
$$

The additional factor $v_n$ accounts for the greater collision flux of particles with higher normal velocities.

## 3. Task 2 – Thermal equilibrium

A particle is followed over 10,000 collisions with exclusively thermal reflections ($\alpha=1$), equal wall temperatures ($T_C=T_H=1$) and hole diameter $d=0$.

The implementation samples velocities immediately after collisions. The expected collision-weighted mean squared speed is $3k_BT=3$, whereas the bulk Maxwellian predicts $2k_BT=2$.

Faster particles collide more frequently, while slower particles spend longer travelling between collisions. To recover the bulk result, velocities must be weighted by their flight durations:

$$
\langle s^2\rangle_{\mathrm{time}}=\frac{\sum_i s_i^2\Delta t_i}{\sum_i\Delta t_i}.
$$

The current implementation calculates collision-weighted averages only. It does not calculate time-weighted averages or statistical error bars. The initial velocity is also sampled from two Rayleigh distributions rather than two normal distributions, although its influence disappears after the first thermal reflection.

## 4. Task 3 – Influence of thermal reflection probability

| Parameter | Value |
|---|---:|
| Cold temperature $T_C$ | 1 |
| Hot temperature $T_H$ | 2 |
| Hole diameter $d$ | 0.1 |
| Independent particles per $\alpha$ | 50 |
| Burn-in collisions per particle | 10,000 |
| Measured collisions per $\alpha$ | 50,000 |
| Thermal reflection probability $\alpha$ | 0–1 (21 values) |

Initial velocities are drawn from the bulk Maxwellian at $T=1.5$. The burn-in period reduces the influence of initial conditions for nonzero $\alpha$. Collision samples are assigned to the cold or hot urn according to the collision position.

The mean-speed ratio is compared with the theoretical prediction

$$
\frac{\langle s\rangle_C}{\langle s\rangle_H}=
\frac{\alpha^{-1}+(c_t+\alpha^{-1})\sqrt{T_C/T_H}}{c_t+\alpha^{-1}+\alpha^{-1}\sqrt{T_C/T_H}},
\qquad c_t=\frac{2\pi}{d}-1.
$$

![Task 3: Mean speed, mean squared speed and mean-speed ratio versus thermal reflection probability.](task3_results.png)

*Figure 1: Velocity moments and comparison of the simulated mean-speed ratio with theory.*

For $\alpha=0$, kinetic energy is conserved and wall temperatures have no influence on particle speeds. The mean-speed ratio is expected to approach unity for a sufficiently sampled ensemble. For $\alpha=1$, outgoing velocities follow the local surface Maxwellian, giving an expected collision-weighted ratio of $\sqrt{T_C/T_H}\approx0.7071$. The supplied interpolation formula instead predicts approximately 0.7150 at this endpoint. Intermediate values describe the competition between thermalisation and energy-conserving reflections.

## 5. Task 4 – Pressure ratio and temperature dependence

The velocity moment ratio is evaluated separately for each urn:

$$
M=\frac{\langle s^2\rangle}{\langle s\rangle}.
$$

The theoretical reference values are

$$
M_{\mathrm{bulk}}=\sqrt{\frac{8k_BT}{\pi}},
\qquad M_{\mathrm{surf}}=3\sqrt{\frac{\pi k_BT}{8}}.
$$

| Temperature | Bulk ratio | Surface ratio |
|---|---:|---:|
| 1 | 1.5958 | 1.8800 |
| 2 | 2.2568 | 2.6587 |

Using the kinetic-theory relationship specified in the exercise, the pressure ratio is estimated as

$$
\frac{p_C}{p_H}=\frac{M_C}{M_H}.
$$

Simulations are repeated for $T_H=1,2,5,10,20$ and 11 equally spaced values of $\alpha$ between zero and one. Each parameter combination uses 25 independent particles, 3,000 burn-in collisions per particle and 10,000 measured collisions in total.

The temperature dependence is approximated by

$$
\frac{p_C}{p_H}\approx\left(\frac{T_C}{T_H}\right)^{\gamma(\alpha)}.
$$

The exponent is determined by least-squares fitting through the origin in logarithmic coordinates:

$$
\gamma(\alpha)=\frac{\sum_j\ln(T_C/T_{H,j})\ln(p_C/p_H)_j}{\sum_j[\ln(T_C/T_{H,j})]^2}.
$$

![Task 4: Moment ratios, pressure ratios and fitted temperature exponent.](task4_results.png)

*Figure 2: Velocity moment ratios, pressure ratios and fitted exponent as functions of $\alpha$.*

For purely specular reflections, the pressure ratio is expected to approach unity, yielding $\gamma(0)=0$. For exclusively thermal reflections, the moment ratios scale with the square root of the wall temperature, yielding $p_C/p_H=\sqrt{T_C/T_H}$ and $\gamma(1)=1/2$.

## 6. Conclusion

The flux-weighted Maxwellian differs from the bulk Maxwellian because particles with higher normal velocities contribute more strongly to the wall collision flux. Increasing the thermal reflection probability strengthens the influence of wall temperatures on velocity moments and pressure differences. The expected limiting behaviour of the pressure exponent is a transition from zero to one-half.

Numerical limitations include finite sample sizes, correlations between successive collisions and potentially insufficient thermalisation at small nonzero $\alpha$. At $\alpha=0$, burn-in cannot thermalise the particle speeds. The numerical outputs and collision simulation function were not available for verification; the results discussed here are theoretical expectations rather than verified simulation measurements.
