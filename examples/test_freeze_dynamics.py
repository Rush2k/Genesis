"""
Test: Runtime entity dynamics freeze.

A ball falls under gravity toward a box sitting on a ground plane.
Press T to toggle the ball's dynamics on/off.
Press G to reset the ball back to its starting position.

Keyboard Controls:
  T   - Toggle ball freeze (dynamics on/off)
  G   - Reset ball to starting position
  Esc - Quit

When frozen, the ball stays in place — no gravity, no velocity drift.
When unfrozen, it resumes falling from where it was.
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

    ball_frozen = False
    ball_start_pos = (0.0, 0.0, 1.5)

    def toggle_freeze():
        global ball_frozen
        ball_frozen = not ball_frozen
        ball.set_active(not ball_frozen)
        state = "FROZEN" if ball_frozen else "ACTIVE"
        gs.logger.warning(f"Ball: {state}")

    def reset_ball():
        ball.set_pos(ball_start_pos)

    is_running = True

    def stop():
        global is_running
        is_running = False

    scene.viewer.register_keybinds(
        Keybind("toggle_freeze", Key.T, KeyAction.PRESS, callback=toggle_freeze),
        Keybind("reset_ball", Key.G, KeyAction.PRESS, callback=reset_ball),
        Keybind("quit", Key.ESCAPE, KeyAction.PRESS, callback=stop),
    )

    try:
        while is_running:
            scene.step()
            if "PYTEST_VERSION" in os.environ:
                break
    except KeyboardInterrupt:
        pass
