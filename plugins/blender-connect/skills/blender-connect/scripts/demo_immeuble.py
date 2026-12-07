# Code a executer DANS Blender (outil execute_blender_code) : petit immeuble R+3 de demonstration.
# Tout va dans la collection TEST_Claude, a 20 m de l'origine ; rien d'existant n'est modifie.
import bpy
from math import radians
from mathutils import Euler

NAME = "TEST_Claude"
if NAME in bpy.data.collections:
    result = {"deja_present": True, "objets": len(bpy.data.collections[NAME].objects)}
else:
    col = bpy.data.collections.new(NAME)
    bpy.context.scene.collection.children.link(col)

    def mat(name, color):
        m = bpy.data.materials.new(name)
        m.diffuse_color = color
        bsdf = next((n for n in m.node_tree.nodes if n.type == 'BSDF_PRINCIPLED'), None) if m.node_tree else None
        if bsdf:
            bsdf.inputs['Base Color'].default_value = color
        return m

    def box(name, x, y, z, m):
        v = [(a*x/2, b*y/2, c*z/2) for a in (-1, 1) for b in (-1, 1) for c in (-1, 1)]
        f = [(0, 1, 3, 2), (4, 6, 7, 5), (0, 4, 5, 1), (2, 3, 7, 6), (0, 2, 6, 4), (1, 5, 7, 3)]
        me = bpy.data.meshes.new(name)
        me.from_pydata(v, [], f)
        me.materials.append(m)
        me.update()
        return me

    def add(name, me, loc):
        o = bpy.data.objects.new(name, me)
        o.location = loc
        col.objects.link(o)

    W, L, H, N, CX = 12.0, 18.0, 3.0, 4, 20.0
    wall = box("TEST_Etage", W, L, H-0.25, mat("TEST_Mur", (0.8, 0.74, 0.64, 1)))
    slab = box("TEST_Dalle", W+0.4, L+0.4, 0.25, mat("TEST_Beton", (0.35, 0.35, 0.36, 1)))
    glass = mat("TEST_Vitrage", (0.08, 0.2, 0.32, 1))
    win_x = box("TEST_Fenetre_X", 0.1, 1.4, 1.5, glass)
    win_y = box("TEST_Fenetre_Y", 1.4, 0.1, 1.5, glass)
    for i in range(N):
        z = i*H
        add(f"TEST_Dalle_{i}", slab, (CX, 0, z+0.125))
        add(f"TEST_Etage_{i}", wall, (CX, 0, z+0.25+(H-0.25)/2))
        for s in (-1, 1):
            for k in range(7):
                add(f"TEST_Fenetre_{i}", win_x, (CX+s*W/2, (k-3)*2.5, z+1.75))
            for k in range(4):
                add(f"TEST_Fenetre_{i}", win_y, (CX+(k-1.5)*2.5, s*L/2, z+1.75))
    add("TEST_Toiture", slab, (CX, 0, N*H+0.125))

    for w in bpy.context.window_manager.windows:
        for a in w.screen.areas:
            if a.type == 'VIEW_3D':
                r = a.spaces.active.region_3d
                r.view_perspective = 'PERSP'
                r.view_rotation = Euler((radians(68), 0, radians(40))).to_quaternion()
                r.view_location = (CX, 0, 6)
                r.view_distance = 45
                a.tag_redraw()
    result = {"cree": True, "objets": len(col.objects)}
