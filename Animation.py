import numpy as np
import matplotlib.pyplot as plt
from matplotlib.animation import FuncAnimation, PillowWriter
from matplotlib.lines import Line2D
from matplotlib.markers import MarkerStyle
from matplotlib.path import Path
from matplotlib.transforms import Affine2D
from run_collision_sim import run_collision_simulation_with_type


def create_particle_animation(
    output_path="particle_motion.gif",
    collision_count=100,
    frames_per_collision=30,
    alpha=0.5,
    hole_length=0.5,
    temperature_cold=1.0,
    temperature_hot=2.0,
    k_b=1.0,
    seed=42,
):
    """Simulate a particle and save its motion through the two urns as a GIF."""
    if collision_count < 1:
        raise ValueError("collision_count must be at least 1")
    if frames_per_collision < 1:
        raise ValueError("frames_per_collision must be at least 1")

    np.random.seed(seed)
    position = np.array([0.0, 0.0])
    velocity = np.random.normal(
        loc=0.0,
        scale=np.sqrt(k_b * (temperature_cold + temperature_hot) / 2.0),
        size=2,
    )
    collision_positions = [position.copy()]
    collision_velocities = [velocity.copy()]
    reflection_types = []

    for _ in range(collision_count):
        position, velocity, reflection_type = run_collision_simulation_with_type(
            alpha=alpha,
            hole_length=hole_length,
            position=position,
            velocity=velocity,
            T_cold=temperature_cold,
            T_hot=temperature_hot,
            k_B=k_b,
        )
        collision_positions.append(position.copy())
        collision_velocities.append(velocity.copy())
        reflection_types.append(reflection_type)

    frame_positions = [collision_positions[0]]
    for start, end in zip(collision_positions, collision_positions[1:]):
        for frame in range(1, frames_per_collision + 1):
            fraction = frame / frames_per_collision
            frame_positions.append(start + fraction * (end - start))
    frame_positions = np.asarray(frame_positions)

    fig, ax = plt.subplots(figsize=(13, 7.5))
    radius = 1.0
    center_offset = np.sqrt(radius**2 - (hole_length / 2.0) ** 2)
    arc_limit = np.arccos(center_offset / radius)
    left_angles = np.linspace(arc_limit, 2 * np.pi - arc_limit, 300)
    right_angles = np.linspace(-np.pi + arc_limit, np.pi - arc_limit, 300)

    left_center = np.array([-center_offset, 0.0])
    right_center = np.array([center_offset, 0.0])
    for center, angles, color in (
        (left_center, left_angles, "tab:blue"),
        (right_center, right_angles, "tab:orange"),
    ):
        ax.plot(
            center[0] + radius * np.cos(angles),
            center[1] + radius * np.sin(angles),
            color=color,
            linewidth=2,
        )

    ax.text(-1.35, 1.12, "Cold urn", color="tab:blue", ha="center", fontsize=12)
    ax.text(1.35, 1.12, "Hot urn", color="tab:orange", ha="center", fontsize=12)
    ax.set(
        xlim=(-2.1, 2.1),
        ylim=(-1.2, 1.35),
        aspect="equal",
    )
    ax.set_title(
        f"Turtle Collisions in an Urn ({collision_count} wall collisions)",
        fontsize=18,
        pad=14,
    )
    ax.set_xlabel("x", fontsize=13)
    ax.set_ylabel("y", fontsize=13)
    ax.tick_params(labelsize=11)
    ax.grid(alpha=0.2)

    trajectory, = ax.plot([], [], color="black", linewidth=1.2, alpha=0.75)
    turtle_vertices = np.array(
        [
            (0.0, 1.0), (-0.12, 0.8), (-0.08, 0.55), (-0.3, 0.3),
            (-0.55, 0.42), (-0.7, 0.35), (-0.5, 0.15), (-0.55, -0.05),
            (-0.4, -0.3), (-0.55, -0.5), (-0.4, -0.65), (-0.25, -0.42),
            (0.0, -0.58), (0.25, -0.42), (0.4, -0.65), (0.55, -0.5),
            (0.4, -0.3), (0.55, -0.05), (0.5, 0.15), (0.7, 0.35),
            (0.55, 0.42), (0.3, 0.3), (0.08, 0.55), (0.12, 0.8),
            (0.0, 1.0),
        ]
    )
    turtle_path = Path(
        turtle_vertices,
        [Path.MOVETO] + [Path.LINETO] * (len(turtle_vertices) - 2)
        + [Path.CLOSEPOLY],
    )
    turtle_marker = MarkerStyle(turtle_path)
    particle, = ax.plot(
        [],
        [],
        linestyle="None",
        marker=turtle_marker,
        color="forestgreen",
        markersize=14,
        zorder=4,
    )
    collision_markers = ax.scatter(
        [],
        [],
        s=220,
        facecolors="none",
        linewidths=1.8,
        zorder=3,
    )

    legend_handles = [
        Line2D(
            [], [], linestyle="None", marker=turtle_marker,
            color="forestgreen", markersize=10, label="Particle",
        ),
        Line2D(
            [], [], linestyle="None", marker="o", markerfacecolor="none",
            markeredgecolor="tab:red", label="Thermal collision",
        ),
        Line2D(
            [], [], linestyle="None", marker="o", markerfacecolor="none",
            markeredgecolor="tab:green", label="Specular collision",
        ),
        Line2D([], [], linestyle="None", label=rf"$\alpha = {alpha:g}$"),
    ]
    fig.legend(
        handles=legend_handles,
        loc="center right",
        bbox_to_anchor=(0.98, 0.5),
        fontsize=12,
        title="Legend",
        title_fontsize=13,
    )
    fig.subplots_adjust(left=0.08, right=0.76, top=0.88, bottom=0.12)

    def update(frame_index):
        visible_positions = frame_positions[: frame_index + 1]
        trajectory.set_data(visible_positions[:, 0], visible_positions[:, 1])
        particle.set_data(
            [frame_positions[frame_index, 0]],
            [frame_positions[frame_index, 1]],
        )
        collision_count_visible = frame_index // frames_per_collision
        if collision_count_visible:
            collision_markers.set_offsets(
                collision_positions[1 : collision_count_visible + 1]
            )
            collision_markers.set_edgecolors(
                [
                    "tab:red" if kind == "thermal" else "tab:green"
                    for kind in reflection_types[:collision_count_visible]
                ]
            )
        else:
            collision_markers.set_offsets(np.empty((0, 2)))
            collision_markers.set_edgecolors([])

        velocity = collision_velocities[frame_index // frames_per_collision]
        angle = np.arctan2(velocity[1], velocity[0]) - np.pi / 2.0
        particle.set_marker(
            MarkerStyle(turtle_path, transform=Affine2D().rotate(angle))
        )
        return trajectory, particle, collision_markers

    animation = FuncAnimation(
        fig,
        update,
        frames=len(frame_positions),
        interval=100,
        blit=True,
    )
    animation.save(output_path, writer=PillowWriter(fps=10))
    plt.close(fig)
    return output_path


if __name__ == "__main__":
    saved_path = create_particle_animation()
    print(f"Saved animation to {saved_path}")

