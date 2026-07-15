import numpy as np
import matplotlib.pyplot as plt
from matplotlib.widgets import Slider, Button
import matplotlib.colors as mcolors
from collections import deque


n = 30
initial_points = [
    (2, 3, 12, 8),
    (5, 10, 10, 5),
    (0, 14, 14, 0),
]
num_points = len(initial_points)

fig_height = 10 + num_points * 0.8
fig = plt.figure(figsize=(14, fig_height))

ax = fig.add_axes([0.1, 0.28 + num_points * 0.03, 0.8, 0.6])

ax.set_title(f"Point movement trajectories on a {n}x{n} grid", fontsize=10)
ax.set_xlabel("X Coordinate", fontsize=12)
ax.set_ylabel("Y Coordinate", fontsize=12)
ax.set_xlim(-0.5, n - 0.5)
ax.set_ylim(-0.5, n - 0.5)
ax.set_xticks(range(n))
ax.set_yticks(range(n))
ax.grid(True, linestyle='-', linewidth=1, alpha=0.7)
ax.set_aspect('equal')

colors = list(mcolors.TABLEAU_COLORS.values())

sliders = []
slider_axes = []

slider_height = 0.02
slider_width = 0.10
slider_start_x = 0.16
slider_start_y = 0.2
vertical_spacing = 0.05
horizontal_spacing = 0.2

for i in range(num_points):
    title_ax = fig.add_axes([slider_start_x,
                             slider_start_y + (num_points - i - 1) * vertical_spacing,
                             0.1, slider_height / 2])
    title_ax.axis('off')
    title_ax.text(0, 0.5, f'Point {i}', fontsize=10, weight='bold', color=colors[i % len(colors)])

    ax_sx = fig.add_axes([slider_start_x,
                         slider_start_y + (num_points - i - 1) * vertical_spacing - 0.02,
                         slider_width, slider_height])
    slider_sx = Slider(ax_sx, 'Start X', 0, n - 1, valinit=initial_points[i][0], valstep=1,
                       facecolor=colors[i % len(colors)], alpha=0.5)
    sliders.append(slider_sx)

    ax_sy = fig.add_axes([slider_start_x + horizontal_spacing,
                         slider_start_y + (num_points - i - 1) * vertical_spacing - 0.02,
                         slider_width, slider_height])
    slider_sy = Slider(ax_sy, 'Start Y', 0, n - 1, valinit=initial_points[i][1], valstep=1,
                       facecolor=colors[i % len(colors)], alpha=0.5)
    sliders.append(slider_sy)

    ax_ex = fig.add_axes([slider_start_x + horizontal_spacing * 2,
                         slider_start_y + (num_points - i - 1) * vertical_spacing - 0.02,
                         slider_width, slider_height])
    slider_ex = Slider(ax_ex, 'End X', 0, n - 1, valinit=initial_points[i][2], valstep=1,
                       facecolor=colors[i % len(colors)], alpha=0.7)
    sliders.append(slider_ex)

    ax_ey = fig.add_axes([slider_start_x + horizontal_spacing * 3,
                         slider_start_y + (num_points - i - 1) * vertical_spacing - 0.02,
                         slider_width, slider_height])
    slider_ey = Slider(ax_ey, 'End Y', 0, n - 1, valinit=initial_points[i][3], valstep=1,
                       facecolor=colors[i % len(colors)], alpha=0.7)
    sliders.append(slider_ey)

button_ax = fig.add_axes([0.7, 0.02, 0.25, 0.04])
reset_button = Button(button_ax, 'Reset all parameters', color='lightgoldenrodyellow', hovercolor='0.975')

DIRECTIONS = [(0, 1), (1, 0), (0, -1), (-1, 0)]


def find_path_with_reservation(sx, sy, ex, ey, reserved):
    if (sx, sy) == (ex, ey):
        return [(sx, sy)]
    if (sx, sy) in reserved or (ex, ey) in reserved:
        return None
    queue = deque([(sx, sy, [])])
    visited = set()
    visited.add((sx, sy))
    while queue:
        x, y, path = queue.popleft()
        current_path = path + [(x, y)]
        if (x, y) == (ex, ey):
            return current_path
        for dx, dy in DIRECTIONS:
            nx, ny = x + dx, y + dy
            if 0 <= nx < n and 0 <= ny < n:
                if (nx, ny) not in reserved and (nx, ny) not in visited:
                    visited.add((nx, ny))
                    queue.append((nx, ny, current_path))
    return None


def build_non_intersecting_paths(points):
    points_to_process = [(i, sx, sy, ex, ey) for i, (sx, sy, ex, ey) in enumerate(points)]
    points_to_process.sort(key=lambda p: abs(p[1] - p[3]) + abs(p[2] - p[4]))
    all_paths = []
    reserved = set()
    conflicts = []
    for i, sx, sy, ex, ey in points_to_process:
        conflict_detected = False
        if (sx, sy) in reserved:
            print(f"Conflict: start of point {i} ({sx},{sy}) is occupied")
            conflict_detected = True
        if (ex, ey) in reserved:
            print(f"Conflict: end of point {i} ({ex},{ey}) is occupied")
            conflict_detected = True
        reserved.add((sx, sy))
        reserved.add((ex, ey))
        if conflict_detected:
            conflicts.append(i)
    for i, sx, sy, ex, ey in points_to_process:
        reserved.discard((sx, sy))
        reserved.discard((ex, ey))
        path = find_path_with_reservation(sx, sy, ex, ey, reserved)
        if path is None:
            print(f"Could not find path for point {i}")
            conflicts.append(i)
        else:
            for cell in path[1:-1]:
                reserved.add(cell)
            reserved.add((sx, sy))
            reserved.add((ex, ey))
            all_paths.append((i, path))
    return all_paths, conflicts


def smooth_path(path):
    if len(path) <= 2:
        return path
    simplified = [path[0]]
    current_dir = (path[1][0] - path[0][0], path[1][1] - path[0][1])
    for i in range(1, len(path) - 1):
        next_dir = (path[i + 1][0] - path[i][0], path[i + 1][1] - path[i][1])
        if next_dir != current_dir:
            simplified.append(path[i])
            current_dir = next_dir
    simplified.append(path[-1])
    return simplified


def draw_trajectories(points):
    ax.clear()
    ax.set_title(f"Point movement trajectories on a {n}x{n} grid", fontsize=14)
    ax.set_xlabel("X Coordinate", fontsize=12)
    ax.set_ylabel("Y Coordinate", fontsize=12)
    ax.set_xlim(-0.5, n - 0.5)
    ax.set_ylim(-0.5, n - 0.5)
    ax.set_xticks(range(n))
    ax.set_yticks(range(n))
    ax.grid(True, linestyle='-', linewidth=1, alpha=0.7)
    ax.set_aspect('equal')
    all_paths, conflicts = build_non_intersecting_paths(points)
    smoothed_paths = []
    for i, path in all_paths:
        smoothed = smooth_path(path)
        smoothed_paths.append((i, smoothed))
    for i, path in smoothed_paths:
        color = colors[i % len(colors)]
        x_vals, y_vals = zip(*path)
        line_style = '-'
        line_color = color
        if i in conflicts:
            line_style = '--'
            line_color = 'red'
        ax.plot(x_vals, y_vals, line_style, color=line_color, linewidth=2, label=f'Point {i}')
        start_x, start_y = path[0]
        end_x, end_y = path[-1]
        if len(path) > 1:
            dx = path[-1][0] - path[-2][0]
            dy = path[-1][1] - path[-2][1]
            ax.arrow(path[-2][0], path[-2][1], dx, dy,
                     head_width=0.3, head_length=0.3,
                     fc=line_color, ec=line_color,
                     length_includes_head=True)
        ax.plot(start_x, start_y, 'o', color=color, markersize=12, markeredgecolor='black', zorder=5)
        ax.plot(end_x, end_y, 's', color=color, markersize=12, markeredgecolor='black', zorder=5)
        label_offset_x = 0.3 if start_x > n / 2 else -0.3
        label_offset_y = 0.3 if start_y > n / 2 else -0.3
        ax.text(start_x + label_offset_x, start_y + label_offset_y, f'S{i}',
                fontsize=9, weight='bold', zorder=6, ha='center', va='center')
        label_offset_x = 0.3 if end_x > n / 2 else -0.3
        label_offset_y = 0.3 if end_y > n / 2 else -0.3
        ax.text(end_x + label_offset_x, end_y + label_offset_y, f'E{i}',
                fontsize=9, weight='bold', zorder=6, ha='center', va='center')
    if conflicts:
        ax.text(0.5, -0.05, f"CONFLICTS AT POINTS: {conflicts}",
                transform=ax.transAxes, color='red', fontsize=12, ha='center', weight='bold')
        ax.text(0.5, -0.12, "Some trajectories cannot be constructed without intersections",
                transform=ax.transAxes, color='black', fontsize=10, ha='center')
    ax.legend(loc='upper right', bbox_to_anchor=(1.35, 1))
    fig.canvas.draw_idle()


def update(val):
    points = []
    for i in range(num_points):
        sx = sliders[4 * i].val
        sy = sliders[4 * i + 1].val
        ex = sliders[4 * i + 2].val
        ey = sliders[4 * i + 3].val
        points.append((sx, sy, ex, ey))
    draw_trajectories(points)


def reset(event):
    for i in range(num_points):
        sx0, sy0, ex0, ey0 = initial_points[i]
        sliders[4 * i].set_val(sx0)
        sliders[4 * i + 1].set_val(sy0)
        sliders[4 * i + 2].set_val(ex0)
        sliders[4 * i + 3].set_val(ey0)


for slider in sliders:
    slider.on_changed(update)
reset_button.on_clicked(reset)

update(None)

plt.show()
