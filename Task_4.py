import os

import matplotlib.pyplot as plt
import numpy as np

from Task_3 import run_one_alpha


def moment_ratios(mean_speeds, mean_squared_speeds):
    """Evaluate <s^2>/<s> for cold and hot urns."""
    mean_speeds = np.asarray(mean_speeds)
    mean_squared_speeds = np.asarray(mean_squared_speeds)
    return mean_squared_speeds / mean_speeds


def pressure_ratio_from_moment_ratios(cold_moment_ratios,
                                      hot_moment_ratios):
    """Pressure ratio obtained from the kinetic-theory moment ratios."""
    return np.asarray(cold_moment_ratios) / np.asarray(hot_moment_ratios)


def fit_gamma(alpha_values, temperature_ratios, pressure_ratios):
    """Fit log(p_C/p_H) = gamma(alpha) * log(T_C/T_H)."""
    temperature_ratios = np.asarray(temperature_ratios)
    log_temperature_ratio = np.log(temperature_ratios)
    gammas = np.empty(len(alpha_values), dtype=float)

    for alpha_index, _ in enumerate(alpha_values):
        log_pressure_ratio = np.log(pressure_ratios[:, alpha_index])
        gammas[alpha_index] = (
            np.dot(log_temperature_ratio, log_pressure_ratio)
            / np.dot(log_temperature_ratio, log_temperature_ratio)
        )

    return gammas


def bulk_moment_ratio(temperature, k_b=1.0):
    return np.sqrt(8.0 * k_b * temperature / np.pi)


def surface_moment_ratio(temperature, k_b=1.0):
    return 3.0 * k_b * temperature / bulk_moment_ratio(
        temperature, k_b
    )


def main():
    k_b = 1.0
    temperature_cold = 1.0
    temperature_hot_values = np.array([1.0, 2.0, 5.0, 10.0, 20.0])
    hole_diameter = 0.1
    alpha_values = np.linspace(0.0, 1.0, 11)
    burn_in_collisions = 3000
    measured_collisions = 10000
    particle_count = 25

    cold_moment_data = np.empty(
        (len(temperature_hot_values), len(alpha_values))
    )
    hot_moment_data = np.empty_like(cold_moment_data)
    pressure_ratio_data = np.empty_like(cold_moment_data)

    temperature_ratios = temperature_cold / temperature_hot_values

    print("T_H  alpha  moment<C>  moment<H>  pC/pH")
    for temperature_index, temperature_hot in enumerate(temperature_hot_values):
        for alpha_index, alpha in enumerate(alpha_values):
            (
                cold_mean,
                cold_squared,
                hot_mean,
                hot_squared,
                _,
                _,
            ) = run_one_alpha(
                alpha=alpha,
                hole_diameter=hole_diameter,
                temperature_cold=temperature_cold,
                temperature_hot=temperature_hot,
                k_b=k_b,
                burn_in_collisions=burn_in_collisions,
                measured_collisions=measured_collisions,
                particle_count=particle_count,
                seed=10000 * (temperature_index + 1) + 100 * alpha_index,
            )

            cold_moment = moment_ratios([cold_mean], [cold_squared])[0]
            hot_moment = moment_ratios([hot_mean], [hot_squared])[0]
            pressure_ratio = pressure_ratio_from_moment_ratios(
                cold_moment, hot_moment
            )

            cold_moment_data[temperature_index, alpha_index] = cold_moment
            hot_moment_data[temperature_index, alpha_index] = hot_moment
            pressure_ratio_data[temperature_index, alpha_index] = pressure_ratio
            print(
                f"{temperature_hot:4.0f}  {alpha:5.2f}  "
                f"{cold_moment:9.5f}  {hot_moment:9.5f}  "
                f"{pressure_ratio:6.5f}"
            )

    gammas = fit_gamma(
        alpha_values, temperature_ratios, pressure_ratio_data
    )

    fixed_hot_temperature = temperature_hot_values == 2.0
    fixed_hot_moment_cold = cold_moment_data[fixed_hot_temperature, :][0]
    fixed_hot_moment_hot = hot_moment_data[fixed_hot_temperature, :][0]

    bulk_moment_ratio_cold = bulk_moment_ratio(temperature_cold, k_b)
    bulk_moment_ratio_hot = bulk_moment_ratio(2.0, k_b)
    surface_moment_ratio_cold = surface_moment_ratio(
        temperature_cold, k_b
    )
    surface_moment_ratio_hot = surface_moment_ratio(2.0, k_b)

    print("\nTask 4 moment comparison at T_H=2:")
    print("alpha  measured<C>  bulk<C>  surface<C>  measured<H>  bulk<H>  surface<H>")
    for alpha_index, alpha in enumerate(alpha_values):
        print(
            f"{alpha:5.2f}  "
            f"{fixed_hot_moment_cold[alpha_index]:10.5f}  "
            f"{bulk_moment_ratio_cold:7.5f}  "
            f"{surface_moment_ratio_cold:9.5f}  "
            f"{fixed_hot_moment_hot[alpha_index]:11.5f}  "
            f"{bulk_moment_ratio_hot:7.5f}  "
            f"{surface_moment_ratio_hot:9.5f}"
        )

    fig, axes = plt.subplots(2, 2, figsize=(12, 9))

    axes[0, 0].plot(
        alpha_values, fixed_hot_moment_cold, "o-", label="Cold urn"
    )
    axes[0, 0].axhline(
        bulk_moment_ratio_cold, linestyle="--",
        label=r"Bulk cold limit $M=\sqrt{8T/\pi}$"
    )
    axes[0, 0].axhline(
        surface_moment_ratio_cold, linestyle=":",
        label=r"Surface cold limit $M=3T/\sqrt{8T/\pi}$"
    )
    axes[0, 0].set(
        title=r"$T_H=2$: cold moment ratio $\langle s^2\rangle/\langle s\rangle$",
        xlabel=r"$\alpha$",
        ylabel=r"$\langle s^2\rangle_C/\langle s\rangle_C$",
    )
    axes[0, 0].legend()

    axes[0, 1].plot(
        alpha_values, fixed_hot_moment_hot, "o-", label="Hot urn"
    )
    axes[0, 1].axhline(
        bulk_moment_ratio_hot, linestyle="--",
        label=r"Bulk hot limit $M=\sqrt{8T/\pi}$"
    )
    axes[0, 1].axhline(
        surface_moment_ratio_hot, linestyle=":",
        label=r"Surface hot limit $M=3T/\sqrt{8T/\pi}$"
    )
    axes[0, 1].set(
        title=r"$T_H=2$: hot moment ratio $\langle s^2\rangle/\langle s\rangle$",
        xlabel=r"$\alpha$",
        ylabel=r"$\langle s^2\rangle_H/\langle s\rangle_H$",
    )
    axes[0, 1].legend()

    for temperature_index, temperature_hot in enumerate(temperature_hot_values):
        axes[1, 0].plot(
            alpha_values,
            pressure_ratio_data[temperature_index],
            "o-",
            label=f"T_H={temperature_hot:g}",
        )
    axes[1, 0].set(
        title=r"Pressure ratio $p_C/p_H$",
        xlabel=r"$\alpha$",
        ylabel=r"$p_C/p_H$",
    )
    axes[1, 0].legend()

    axes[1, 1].plot(alpha_values, gammas, "o-", label=r"$\gamma$")
    axes[1, 1].axhline(0.0, linestyle="--", color="gray")
    axes[1, 1].axhline(
        0.5, linestyle=":", color="gray", label=r"$\gamma=1/2$"
    )
    axes[1, 1].set(
        title=r"Temperature exponent $\gamma(\alpha)$",
        xlabel=r"$\alpha$",
        ylabel=r"$\gamma$",
        ylim=(-0.05, 0.55),
    )
    axes[1, 1].legend()

    fig.tight_layout()
    output_path = os.path.join(
        os.path.dirname(__file__), "task4_results.png"
    )
    fig.savefig(output_path, dpi=150)
    plt.show()

    print("\nFitted gamma:")
    for alpha, gamma in zip(alpha_values, gammas):
        print(f"alpha={alpha:.2f}: gamma={gamma:.5f}")

    np.savetxt(
        os.path.join(os.path.dirname(__file__), "task4_gamma.csv"),
        np.column_stack((alpha_values, gammas)),
        delimiter=",",
        header="alpha,gamma",
        comments="",
    )
    np.savetxt(
        os.path.join(os.path.dirname(__file__), "task4_pressure_ratios.csv"),
        np.column_stack(
            (
                np.repeat(temperature_hot_values, len(alpha_values)),
                np.tile(alpha_values, len(temperature_hot_values)),
                pressure_ratio_data.ravel(),
            )
        ),
        delimiter=",",
        header="T_H,alpha,p_C_over_p_H",
        comments="",
    )
    print(f"Saved plot to {output_path}")


if __name__ == "__main__":
    main()
