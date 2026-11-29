"""
Task 3: stationary particle speeds in a two-urn system.

The particle is followed through wall-collision events.  For every event,
the urn containing the collision point is used for the statistical sample.
"""

import os

import matplotlib.pyplot as plt
import numpy as np

from run_collision_sim import run_collision_simulation


def sample_bulk_velocity(k_b, temperature):
    #Draw a two-dimensional velocity from the bulk Maxwellian.
    standard_deviation = np.sqrt(k_b * temperature)
    return np.array(
        [
            np.random.normal(loc=0.0, scale=standard_deviation),
            np.random.normal(loc=0.0, scale=standard_deviation),
        ]
    )


def run_one_alpha(alpha, hole_diameter, temperature_cold,
                  temperature_hot, k_b, burn_in_collisions,
                  measured_collisions, particle_count=50, seed=None):
    #Measure mean and mean-squared speed in each urn for each alpha.
    if seed is not None:
        np.random.seed(seed)

    initial_temperature = 0.5 * (temperature_cold + temperature_hot)
    cold_speeds = []
    hot_speeds = []

    collisions_per_particle = measured_collisions // particle_count
    for particle_index in range(particle_count):

        # Each particle starts at the system center with an independent bulk-Maxwellian velocity at the average initial temperature.

        position = np.array([0.0, 0.0]) #create new particle at center
        velocity = sample_bulk_velocity(k_b, initial_temperature) #initiate velocity for each particle

        total_collisions = burn_in_collisions + collisions_per_particle
        for collision_index in range(total_collisions): #calculate new position and velocity after every collision for each partcile
            position, velocity = run_collision_simulation(
                alpha=alpha,
                hole_length=hole_diameter,
                position=position,
                velocity=velocity,
                T_hot=temperature_hot,
                T_cold=temperature_cold,
                k_B=k_b,
            )

            # Collision samples are used only after equilibration (the burn-in), so the recorded speeds describe the stationary state.
            if collision_index >= burn_in_collisions:
                speed = np.linalg.norm(velocity)
                if position[0] < 0.0:
                    cold_speeds.append(speed)
                else:
                    hot_speeds.append(speed)

    cold_speeds = np.asarray(cold_speeds)
    hot_speeds = np.asarray(hot_speeds)

    if cold_speeds.size == 0 or hot_speeds.size == 0:
        raise RuntimeError(
            "One urn received no collision samples. Increase measured_collisions."
        )

    return (
        np.mean(cold_speeds),
        np.mean(cold_speeds ** 2),
        np.mean(hot_speeds),
        np.mean(hot_speeds ** 2),
        cold_speeds.size,
        hot_speeds.size,
    )


def theoretical_speed_ratio(alpha_values, temperature_cold,
                            temperature_hot, hole_diameter):
    #Evaluate the theoretical mean-speed ratio.
    temperature_ratio_sqrt = np.sqrt(temperature_cold / temperature_hot)
    c_t = 2.0 * np.pi / hole_diameter - 1.0
    

    # Mean cosine of a uniform 2D half-space direction is 2/pi.
    mean_cosine = 2.0 / np.pi

    ratios = np.empty_like(alpha_values, dtype=float)
    for index, alpha in enumerate(alpha_values):
        if alpha == 0:
            # Limit alpha -> 0: the alpha^-1 terms dominate.
            ratios[index] = 1.0 + temperature_ratio_sqrt
        else:
            inverse_alpha = 1.0 / alpha
            ratios[index] = (inverse_alpha+(c_t+inverse_alpha)*temperature_ratio_sqrt)/(c_t + inverse_alpha + mean_cosine * temperature_ratio_sqrt)

    return ratios


def main():
    k_b = 1.0
    temperature_cold = 1.0
    temperature_hot = 2.0
    hole_diameter = 0.1

    alpha_values = np.linspace(0.0, 1.0, 21)
    burn_in_collisions = 10000
    measured_collisions = 50000

    mean_speed_cold = []
    mean_squared_cold = []
    mean_speed_hot = []
    mean_squared_hot = []

    print("alpha   <s>C    <s^2>C     <s>H    <s^2>H")
    for run_index, alpha in enumerate(alpha_values):
        cold_mean, cold_squared, hot_mean, hot_squared, _, _ = run_one_alpha(
            alpha=alpha,
            hole_diameter=hole_diameter,
            temperature_cold=temperature_cold,
            temperature_hot=temperature_hot,
            k_b=k_b,
            burn_in_collisions=burn_in_collisions,
            measured_collisions=measured_collisions,
            seed=1000 + run_index,
        )
        mean_speed_cold.append(cold_mean)
        mean_squared_cold.append(cold_squared)
        mean_speed_hot.append(hot_mean)
        mean_squared_hot.append(hot_squared)
        print(
            f"{alpha:.2f}  {cold_mean:.5f}  {cold_squared:.5f}  "
            f"{hot_mean:.5f}  {hot_squared:.5f}"
        )

    mean_speed_cold = np.asarray(mean_speed_cold)
    mean_squared_cold = np.asarray(mean_squared_cold)
    mean_speed_hot = np.asarray(mean_speed_hot)
    mean_squared_hot = np.asarray(mean_squared_hot)
    measured_speed_ratio = mean_speed_cold / mean_speed_hot
    theoretical_ratio = theoretical_speed_ratio(
        alpha_values, temperature_cold, temperature_hot, hole_diameter
    )

    fig, axes = plt.subplots(2, 2, figsize=(12, 9))
    axes[0, 0].plot(alpha_values, mean_speed_cold, "o-", label="Cold urn")
    axes[0, 0].plot(alpha_values, mean_speed_hot, "o-", label="Hot urn")
    axes[0, 0].set(title="Mean speed", xlabel=r"$\alpha$", ylabel=r"$\langle s\rangle$")
    axes[0, 0].legend()

    axes[0, 1].plot(alpha_values, mean_squared_cold, "o-", label="Cold urn")
    axes[0, 1].plot(alpha_values, mean_squared_hot, "o-", label="Hot urn")
    axes[0, 1].set(title="Mean squared speed", xlabel=r"$\alpha$", ylabel=r"$\langle s^2\rangle$")
    axes[0, 1].legend()

    axes[1, 0].plot(alpha_values, measured_speed_ratio, "o-", label="Simulation")
    axes[1, 0].plot(alpha_values, theoretical_ratio, "--", label="Theory")
    axes[1, 0].set(title="Ratio of mean speeds", xlabel=r"$\alpha$", ylabel=r"$\langle s\rangle_C/\langle s\rangle_H$")
    axes[1, 0].legend()

    axes[1, 1].axis("off")
    axes[1, 1].text(
        0.05,
        0.50,
        "Task 3 limits\n"
        f"alpha = 0: specular-only limit\n"
        f"alpha = 1: fully thermal limit\n"
        f"hole diameter d = {hole_diameter}\n"
        f"T_C = {temperature_cold}, T_H = {temperature_hot}",
        fontsize=11,
        va="center",
    )

    fig.tight_layout()
    output_path = os.path.join(os.path.dirname(__file__), "task3_results.png")
    fig.savefig(output_path, dpi=150)
    plt.show()
    print(f"Saved plot to {output_path}")


if __name__ == "__main__":
    main()