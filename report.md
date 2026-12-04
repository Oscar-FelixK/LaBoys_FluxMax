# Group report

# Flux-weighted Maxwellian and thermal particle dynamics

The project investigates particle motion in two connected circular urns with different wall temperatures. At each wall collision, a particle undergoes thermal reflection with probability $\alpha$ or specular reflection with probability $1-\alpha$. We study how these mechanisms affect the velocity moments and pressure ratio. Reduced units ($m=k_B=r=1$) are used throughout.

## Layout of the algorithm, functions to be created

The simulation propagates particles from one collision to the next, updates their velocities according to the reflection rule and collects speed statistics separately for each urn.

| Function | Input | Functionality and output |
|---|---|---|
| `thermal_relfection` | Surface normal, temperature, $k_B$ | Samples a Rayleigh-distributed normal component and a normally distributed tangential component; returns the reflected velocity. |
| `specular_reflection` | Surface normal, incoming velocity | Reverses the normal velocity component while conserving speed; returns the reflected velocity. |
| `run_collision_simulation` | Position, velocity, $\alpha$, hole diameter, temperatures, $k_B$ | Advances the particle by one collision and returns its updated position and velocity. |
| `sample_bulk_velocity` | $k_B$, temperature | Returns two independent normally distributed velocity components. |
| `run_one_alpha` | $\alpha$, geometry, temperatures, sample sizes, particle count, seed | Returns the mean speed, mean squared speed and sample count for each urn after burn-in. |
| `theoretical_speed_ratio` | $\alpha$ values, temperatures, hole diameter | Returns the theoretical cold-to-hot mean-speed ratio. |
| `moment_ratios` | Mean speeds, mean squared speeds | Returns $\langle s^2\rangle/\langle s\rangle$. |
| `pressure_ratio_from_moment_ratios` | Cold and hot moment ratios | Returns the estimated pressure ratio. |
| `fit_gamma` | $\alpha$ values, temperature ratios, pressure ratios | Returns the fitted temperature exponent for each $\alpha$. |

The thermal reflection rule samples the flux-weighted Maxwellian

$$
f_{\mathrm{surf}}(v_n,v_t)\propto v_n\exp\left(-\frac{v_n^2+v_t^2}{2k_BT}\right),\qquad v_n>0.
$$

The factor $v_n$ accounts for the higher collision flux of particles with larger normal velocities. Specular reflection instead uses $\vec v'=\vec v-2(\vec v\cdot\vec n)\vec n$, where $\vec n$ is a unit normal.

## How to run the code

Install the required Python packages and run the scripts from the project directory:

```bash
python3 -m pip install numpy matplotlib
python3 Task_1.py
python3 Task_2.py
python3 Task_3.py
python3 Task_4.py
```

The filenames above assume the `Task_1.py`–`Task_4.py` naming convention; adjust them if necessary. The module `run_collision_sim.py` and its dependencies must be available in the project directory. No command-line arguments are required. Parameters are defined directly in the scripts.

| Parameter | Task 1 | Task 2 | Task 3 | Task 4 |
|---|---:|---:|---:|---:|
| Cold temperature | — | 1 | 1 | 1 |
| Hot temperature | — | 1 | 2 | 1, 2, 5, 10, 20 |
| Hole diameter | — | 0 | 0.1 | 0.1 |
| $\alpha$ | — | 1 | 21 values, 0–1 | 11 values, 0–1 |
| Particles | — | 1 | 50 | 25 |
| Burn-in per particle | — | 0 | 10,000 | 3,000 |
| Measured samples per setting | 10,000 | 10,000 | 50,000 | 10,000 |

Task 1 uses a wall temperature of 1. Tasks 3 and 4 use fixed random seeds for reproducibility.

## Resulting files

| File | Format and content |
|---|---|
| `task3_results.png` | PNG figure showing velocity moments and comparison of the mean-speed ratio with theory. |
| `task4_results.png` | PNG figure showing moment ratios, pressure ratios and fitted $\gamma$. |
| `task4_gamma.csv` | CSV containing $\alpha$ and fitted $\gamma$. |
| `task4_pressure_ratios.csv` | CSV containing hot temperature, $\alpha$ and pressure ratio. |

Tasks 1 and 2 print the velocity moments to the terminal. Tasks 3 and 4 also print their numerical results.

## Successful tests

Task 1 implements a statistical validation using 10,000 sampled velocities. The theoretical targets at $T=1$ are:

| Quantity | Expected value |
|---|---:|
| Surface mean speed | 1.5958 |
| Surface mean squared speed | 3.0000 |
| Bulk mean squared speed | 2.0000 |

The code in Task 3 also checks that both urns receive collision samples. Additional consistency checks are speed conservation under specular reflection and the limiting pressure exponents $\gamma(0)=0$ and $\gamma(1)=0.5$.

The actual test outputs have not been included in this report draft, so successful completion of these checks has not yet been confirmed here.

## Problems

- Task 2 samples velocities at collision events instead of weighting them by flight duration. It therefore tests the surface distribution but does not yet numerically recover the bulk mean squared speed. Error bars are also missing.
- Task 2 initializes both Cartesian velocity components using Rayleigh distributions rather than normal distributions. This initial condition is overwritten at the first thermal reflection.
- Successive collisions can be correlated, particularly at small $\alpha$. At $\alpha=0$, burn-in cannot thermalise the particles because their speeds are conserved.
- The implementation of `run_collision_simulation` and the numerical outputs were not available when preparing this report. Collision geometry, convergence and measured agreement with theory remain to be verified.

## Results (speed tests etc.)

### Tasks 1 and 2: Velocity distributions

The theoretical surface moments are

$$
\langle s\rangle_{\mathrm{surf}}=\sqrt{\frac{8k_BT}{\pi}},\qquad
\langle s^2\rangle_{\mathrm{surf}}=3k_BT.
$$

At equilibrium, collision sampling favours fast particles, while slow particles spend longer between collisions. A time-weighted average is required to recover the bulk result $2k_BT$:

$$
\langle s^2\rangle_{\mathrm{time}}=\frac{\sum_i s_i^2\Delta t_i}{\sum_i\Delta t_i}.
$$

### Task 3: Influence of thermal reflection

![Figure 1: Mean speed, mean squared speed and mean-speed ratio versus alpha.](task3_results.png)

At $\alpha=0$, specular reflection conserves particle speed and the expected ensemble mean-speed ratio is 1. At $\alpha=1$, outgoing velocities follow the local surface Maxwellian, giving a cold-to-hot mean-speed ratio of $\sqrt{1/2}\approx0.7071$. The supplied theoretical interpolation formula gives approximately 0.7150 at this endpoint, a small discrepancy worth comparing with the simulation.

### Task 4: Pressure ratio

![Figure 2: Moment ratios, pressure ratios and fitted temperature exponent.](task4_results.png)

The moment ratio $M=\langle s^2\rangle/\langle s\rangle$ is compared with the bulk and surface references:

$$
M_{\mathrm{bulk}}=\sqrt{\frac{8k_BT}{\pi}},\qquad M_{\mathrm{surf}}=3\sqrt{\frac{\pi k_BT}{8}}.
$$

Using the pressure estimator specified in the exercise, $p_C/p_H=M_C/M_H$, the exponent is fitted by least squares through the origin in logarithmic coordinates:

$$
\ln(p_C/p_H)=\gamma(\alpha)\ln(T_C/T_H).
$$

The expected limits are $\gamma(0)=0$ for purely specular reflection and $\gamma(1)=1/2$ for purely thermal reflection. Intermediate values describe the transition between these regimes.

The figures are linked to the output filenames of the scripts. The statements above describe theoretical expectations; measured agreement and fitted numerical values should be added after reviewing the generated figures and CSV files.

## AI Declaration
Differnet large language models were used to help produce the code. Notably Claude wrote the script for the collision normal and Copilot assisted with creating the code for Task 3 and 4.