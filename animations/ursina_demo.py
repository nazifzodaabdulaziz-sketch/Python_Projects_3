import math

from ursina import Ursina, Entity, Vec3, camera, color, held_keys


def run() -> None:
    app = Ursina(title="Ursina - Neon Rift")
    camera.position = (0, 5, -16)
    camera.look_at(Vec3(0, 0, 0))

    center = Entity()
    rings = []
    particles = []

    for ring_index in range(5):
        ring = Entity(
            parent=center,
            model="circle",
            scale=2.5 + ring_index * 0.9,
            color=color.rgba(
                80 + ring_index * 35,
                180,
                255,
                150,
            ),
            double_sided=True,
            y=-0.1 * ring_index,
        )
        ring.rotation_x = 70 + ring_index * 8
        rings.append(ring)

    for particle_index in range(220):
        angle = particle_index * 2.399963
        radius = 1.2 + (particle_index % 35) * 0.12
        particle = Entity(
            parent=center,
            model="sphere",
            position=(
                math.cos(angle) * radius,
                math.sin(particle_index * 0.51) * 2,
                math.sin(angle) * radius,
            ),
            scale=0.025 + (particle_index % 5) * 0.008,
            color=color.cyan if particle_index % 2 else color.magenta,
        )
        particles.append(particle)

    def update() -> None:
        center.rotation_y += 18 * app.time.dt

        for index, ring in enumerate(rings):
            ring.rotation_z += (8 + index * 3) * app.time.dt
            ring.scale = (
                2.5
                + index * 0.9
                + math.sin(app.time.time * 2 + index) * 0.12
            )

        for index, particle in enumerate(particles):
            particle.y += (
                math.sin(app.time.time * 2 + index) * app.time.dt * 0.12
            )

        if held_keys["escape"]:
            app.stop()

    app.update = update
    app.run()
