"""
Test: Runtime entity dynamics freeze and collision toggle.

A ball falls under gravity toward a box sitting on a ground plane.

Keyboard Controls:
  T   - Toggle ball dynamics freeze (on/off)
  B   - Toggle ball collision (on/off)
  G   - Reset ball to starting position
  Esc - Quit
"""

import os

import genesis as gs
from genesis.vis.keybindings import Key, KeyAction, Keybind

if __name__ == "__main__":
    gs.init(precision="32", logging_level="warning", backend=gs.cpu)

    scene = gs.Scene(
        sim_options=gs.options.SimOptions(
            substeps=4,
        ),
        rigid_options=gs.options.RigidOptions(
            enable_collision=True,
            gravity=(0, 0, -9.8),
        ),
        viewer_options=gs.options.ViewerOptions(
            camera_pos=(2.0, 0.0, 1.5),
            camera_lookat=(0.0, 0.0, 0.5),
            camera_fov=50,
            max_FPS=60,
        ),
        show_viewer=True,
    )

    plane = scene.add_entity(gs.morphs.Plane())

    box = scene.add_entity(
        morph=gs.morphs.Box(
            pos=(0.0, 0.0, 0.1),
            size=(0.3, 0.3, 0.2),
        ),
        surface=gs.surfaces.Default(color=(0.4, 0.6, 0.9)),
    )

    ball = scene.add_entity(
        morph=gs.morphs.Sphere(
            pos=(0.0, 0.0, 1.5),
            radius=0.1,
        ),
        surface=gs.surfaces.Default(color=(0.9, 0.3, 0.3)),
    )

    scene.build()

    ball_start_pos = (0.0, 0.0, 1.5)
    pending = {}  # keybind callbacks just set flags; main loop applies them

    def flag(name):
        pending[name] = True

    is_running = True

    scene.viewer.register_keybinds(
        Keybind("toggle_freeze", Key.T, KeyAction.PRESS, callback=flag, args=("freeze",)),
        Keybind("toggle_collision", Key.B, KeyAction.PRESS, callback=flag, args=("collision",)),
        Keybind("reset_ball", Key.G, KeyAction.PRESS, callback=flag, args=("reset",)),
        Keybind("quit", Key.ESCAPE, KeyAction.PRESS, callback=flag, args=("quit",)),
    )

    ball_frozen = False
    ball_collision_off = False

    try:
        while is_running:
            if pending.pop("freeze", False):
                ball_frozen = not ball_frozen
                ball.set_active(not ball_frozen)
                gs.logger.warning(f"Ball: {'FROZEN' if ball_frozen else 'ACTIVE'}")
            if pending.pop("collision", False):
                ball_collision_off = not ball_collision_off
                ball.set_collision_active(not ball_collision_off)
                gs.logger.warning(f"Ball collision: {'OFF' if ball_collision_off else 'ON'}")
            if pending.pop("reset", False):
                ball.set_pos(ball_start_pos)
            if pending.pop("quit", False):
                break
            scene.step()
            if "PYTEST_VERSION" in os.environ:
                break
    except KeyboardInterrupt:
        pass
