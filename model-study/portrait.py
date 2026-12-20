"""Charlie portrait study. Run with blender -b -P portrait.py in output directory."""

import bpy as b, random, os
from math import *
from mathutils import Vector as V, noise

b.ops.wm.read_factory_settings(use_empty=True)
random.seed(82)
rand = random.random
scene = b.context.scene
scene.render.engine = "CYCLES"
scene.cycles.samples = 24
scene.cycles.sample_clamp_indirect = 2
scene.render.filter_size = 2.8
scene.use_nodes = True
tree = scene.node_tree
blur = tree.nodes.new("CompositorNodeBlur")
blur.filter_type = "GAUSS"
blur.size_x = blur.size_y = 2
tree.links.new(tree.nodes.get("Render Layers").outputs[0], blur.inputs[0])
tree.links.new(blur.outputs[0], tree.nodes.get("Composite").inputs[0])
scene.cycles.use_denoising = False
scene.render.resolution_percentage = 100
scene.world = b.data.worlds.new("Sky")
scene.world.color = (0.48, 0.54, 0.65)


def mat(name, c, r=0.62):
    m = b.data.materials.new(name)
    m.use_nodes = True
    p = m.node_tree.nodes["Principled BSDF"]
    p.inputs["Base Color"].default_value = (*c, 1)
    p.inputs["Roughness"].default_value = r
    return m


milk = mat("Ivory", (0.92, 0.87, 0.78))
white = mat("Snow", (0.99, 0.977, 0.944))
warm = mat("Biscuit", (0.81, 0.68, 0.54))
ink = mat("Iris", (0.009, 0.006, 0.005), 0.14)
nose = mat("Leather", (0.012, 0.011, 0.014), 0.34)
dark = mat("Lip", (0.009, 0.004, 0.005))
pink = mat("Rose", (0.62, 0.14, 0.21), 0.37)
head = b.data.objects.new("Tilt", None)
scene.collection.objects.link(head)
head.location = (0, -0.76, 1.94)
head.rotation_euler = (0.08, -0.11, 0.16)
parent = None


def oval(name, pos, size, m=white, count=0, length=0.07, flow=0, angle=0):
    b.ops.mesh.primitive_uv_sphere_add(segments=48, ring_count=32)
    o = b.context.object
    o.name = name
    o.parent = parent
    o.location = pos
    o.rotation_euler.x = angle
    o.data.materials.append(m)

    def surface(n):
        v = V(a * d for a, d in zip(size, n))
        return v + n * (0.017 * noise.noise(v * 16) if count else 0)

    for vert in o.data.vertices:
        vert.co = surface(vert.co.copy())
    for f in o.data.polygons:
        f.use_smooth = True
    if not count:
        return
    c = b.data.curves.new(name + " fleece", "CURVE")
    c.dimensions = "3D"
    c.bevel_depth = 1
    c.bevel_resolution = 0
    hair = b.data.objects.new(c.name, c)
    scene.collection.objects.link(hair)
    hair.parent = o
    c.materials.append(m)
    for i in range(count):
        z = 2 * rand() - 1
        a = rand() * tau
        s = sqrt(1 - z * z)
        n = V((s * cos(a), s * sin(a), z))
        root = surface(n)
        normal = V(x / y for x, y in zip(n, size)).normalized()
        u = normal.orthogonal().normalized()
        v = normal.cross(u)
        phase = rand() * tau
        L = length * (0.55 + 0.7 * rand())
        d = (
            normal * L
            + V((0, 0, -flow * L))
            + (u * cos(phase) + v * sin(phase)) * 0.024
        )
        for j in range(3):
            strand = c.splines.new("POLY")
            strand.points.add(9)
            phi = phase + rand() * 0.7
            k = 6 + rand() * 5
            for h, p in enumerate(strand.points):
                t = h / 9
                w = phi + t * k
                pt = (
                    root
                    - normal * 0.012
                    + d * t
                    + (u * cos(w) + v * sin(w)) * (0.009 + 0.005 * t)
                )
                p.co = (*pt, 1)
                p.radius = 0.0042 * (1 - 0.94 * t * t)


oval("Back", (0, 0.13, 1.14), (0.395, 0.86, 0.395), white, 2850)
oval("Chest", (0, -0.41, 1.13), (0.43, 0.44, 0.51), white, 1500)
oval("Ruff", (0, -0.54, 1.5), (0.35, 0.36, 0.46), white, 930)
for i in [-1, 1]:
    for y in [-0.48, 0.73]:
        x = i * 0.242
        if y > 0:
            oval("Haunch", (x, 0.65, 0.94), (0.225, 0.305, 0.46), white, 750)
        oval("Leg", (x, y, 0.55), (0.148, 0.156, 0.49), white, 780, 0.057, 0.25)
        oval("Paw", (x, y - 0.057, 0.13), (0.155, 0.204, 0.105), milk, 370, 0.048, 0.32)
oval("Tail base", (0, 0.96, 1.51), (0.118, 0.127, 0.365), white, 550, 0.085, 0, -0.25)
oval("Plume", (0, 0.77, 1.8), (0.175, 0.38, 0.175), white, 1380, 0.14, 0.55, 0.38)
parent = head
oval("Crown", (0, 0, 0.027), (0.586, 0.489, 0.535), white, 4100, 0.078, 0.16)
for i in [-1, 1]:
    oval(
        "Ear",
        (i * 0.535, 0.024, -0.098),
        (0.168, 0.242, 0.275),
        milk,
        1250,
        0.087,
        1.23,
    )
    oval(
        "Cheek",
        (i * 0.29, -0.305, -0.139),
        (0.218, 0.17, 0.202),
        white,
        640,
        0.054,
        0.3,
    )
    oval("Socket", (i * 0.203, -0.462, 0.005), (0.094, 0.045, 0.089), warm, 200, 0.025)
    oval("Eye", (i * 0.203, -0.493, 0.005), (0.072, 0.066, 0.073), ink)
    oval("Catchlight", (i * 0.203 - 0.019, -0.552, 0.03), (0.009,) * 3, white)
    oval(
        "Whiskers",
        (i * 0.113, -0.549, -0.147),
        (0.17, 0.14, 0.123),
        milk,
        680,
        0.046,
        0.46,
    )
oval("Chin", (0, -0.412, -0.355), (0.195, 0.165, 0.095), milk, 410, 0.047)
oval("Smile", (0, -0.56, -0.285), (0.19, 0.094, 0.119), dark)
oval("Tongue", (0, -0.653, -0.317), (0.097, 0.123, 0.029), pink, angle=0.24)
for i in [-1, 1]:
    oval("Tooth", (i * 0.119, -0.638, -0.272), (0.016, 0.014, 0.032))
oval("Nose", (0, -0.711, -0.107), (0.116, 0.079, 0.084), nose)
for i in [-1, 1]:
    oval("Nostril", (i * 0.055, -0.779, -0.111), (0.026, 0.012, 0.017), dark)
b.ops.mesh.primitive_plane_add(size=200, location=(0, 0, -0.01))
b.context.object.data.materials.append(mat("Sea glass", (0.135, 0.24, 0.241)))


def aim(o, target):
    o.rotation_euler = (V(target) - o.location).to_track_quat("-Z", "Y").to_euler()


for loc, power, size in [
    ((-3, -4, 5), 380, 3),
    ((2, 3, 4), 540, 2),
    ((4, -2, 3), 115, 3),
]:
    b.ops.object.light_add(type="AREA", location=loc)
    l = b.context.object
    l.data.energy = power
    l.data.size = size
    aim(l, (0, 0, 1))
b.ops.object.camera_add()
cam = scene.camera = b.context.object
cam.data.type = "ORTHO"
for name, loc, target, scale in [
    ("Charlie", (4.8, -5, 2.85), (0, 0, 1.28), 3.55),
    ("Smile", (1, -6, 2.5), (0, -0.76, 1.89), 1.97),
]:
    cam.location = loc
    aim(cam, target)
    cam.data.ortho_scale = scale
    scene.render.resolution_x = 840
    scene.render.resolution_y = 760
    scene.render.filepath = os.path.abspath(name + ".png")
    if name == "Charlie":
        b.ops.wm.save_as_mainfile(
            filepath=os.path.abspath("Charlie.blend"), compress=True
        )
    b.ops.render.render(write_still=True)
