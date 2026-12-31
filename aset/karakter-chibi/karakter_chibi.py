"""
Sistem Karakter 3D Chibi Skill Dewa (Fahri, 2026-12-31)
Geometri 3D prosedural bervolume (Blender), keluarga gaya referensi Fahri:
kepala besar membulat persegi lembut ~47% tinggi, wajah kulit hangat matte,
blush oranye, mata oval besar ber-highlight, badan kecil membulat, lengan
pendek stubby, kaki sangat pendek, sepatu oval, kostum peran detail terbaca.
Karakter orisinal; kostum peran generik Indonesia.
Rig: hierarki empty pivot root>hips>torso>head, shoulder>elbow, hip>knee.
"""
import bpy, math, os, sys
from mathutils import Vector, Quaternion

BASE = os.path.expanduser('~/workspace/projects/tiktok-otomatis/karakter-3d-chibi-skill-dewa')
RENDER_DIR = os.path.join(BASE, 'renders')
os.makedirs(RENDER_DIR, exist_ok=True)

# ---------- scene reset ----------
bpy.ops.wm.read_factory_settings(use_empty=True)
scene = bpy.context.scene
scene.render.engine = 'CYCLES'
scene.cycles.samples = 24
scene.cycles.use_denoising = True
scene.cycles.device = 'CPU'
scene.render.film_transparent = True
scene.view_settings.view_transform = 'Standard'
scene.view_settings.look = 'None'
world = bpy.data.worlds.new('World'); scene.world = world
world.use_nodes = True
world.node_tree.nodes['Background'].inputs[0].default_value = (0.75, 0.82, 0.95, 1)
world.node_tree.nodes['Background'].inputs[1].default_value = 0.35

# ---------- materials ----------
_mats = {}
def mat(name, color, rough=0.62, alpha=1.0, emission=None, pattern=None, color2=None):
    if name in _mats: return _mats[name]
    m = bpy.data.materials.new(name); m.use_nodes = True
    bsdf = m.node_tree.nodes['Principled BSDF']
    bsdf.inputs['Base Color'].default_value = (*color, 1)
    bsdf.inputs['Roughness'].default_value = rough
    bsdf.inputs['Alpha'].default_value = alpha
    if emission:
        bsdf.inputs['Emission Color'].default_value = (*emission, 1)
        bsdf.inputs['Emission Strength'].default_value = 1.6
    if pattern:
        nt = m.node_tree
        tex = nt.nodes.new('ShaderNodeTexCoord')
        mapping = nt.nodes.new('ShaderNodeMapping')
        nt.links.new(tex.outputs['Object'], mapping.inputs['Vector'])
        if pattern == 'batik':
            mapping.inputs['Scale'].default_value = (7, 7, 7)
            mapping.inputs['Rotation'].default_value = (0, 0, math.radians(45))
            node = nt.nodes.new('ShaderNodeTexChecker')
            node.inputs['Color1'].default_value = (*color, 1)
            node.inputs['Color2'].default_value = (*(color2 or (0.45,0.28,0.10)), 1)
            node.inputs['Scale'].default_value = 1.0
            nt.links.new(mapping.outputs['Vector'], node.inputs['Vector'])
            nt.links.new(node.outputs['Color'], bsdf.inputs['Base Color'])
        elif pattern == 'stripes':
            mapping.inputs['Scale'].default_value = (1, 1, 9)
            node = nt.nodes.new('ShaderNodeTexWave')
            node.wave_type = 'BANDS'; node.bands_direction = 'Z'
            node.inputs['Scale'].default_value = 1.0
            node.inputs['Distortion'].default_value = 0.0
            ramp = nt.nodes.new('ShaderNodeValToRGB')
            ramp.color_ramp.elements[0].color = (*color, 1)
            ramp.color_ramp.elements[1].color = (*(color2 or (0.9,0.95,0.9)), 1)
            ramp.color_ramp.elements[0].position = 0.35
            ramp.color_ramp.elements[1].position = 0.65
            nt.links.new(mapping.outputs['Vector'], node.inputs['Vector'])
            nt.links.new(node.outputs['Fac'], ramp.inputs['Fac'])
            nt.links.new(ramp.outputs['Color'], bsdf.inputs['Base Color'])
    _mats[name] = m
    return m

def C(hexs):
    h = hexs.lstrip('#')
    return tuple((int(h[i:i+2], 16)/255)**2.2 for i in (0, 2, 4))  # sRGB->linear

# ---------- primitive helpers ----------
def _finish(obj, material, parent=None, smooth=True):
    if material: obj.data.materials.append(material)
    if smooth and obj.type == 'MESH':
        for p in obj.data.polygons: p.use_smooth = True
    if parent:
        bpy.context.view_layer.update()
        obj.parent = parent
        obj.matrix_parent_inverse = parent.matrix_world.inverted()
    return obj

def superellipsoid(name, center, radii, material, parent=None, exponent=0.72, rot=(0,0,0)):
    bpy.ops.mesh.primitive_uv_sphere_add(segments=48, ring_count=32, radius=1.0, location=center)
    obj = bpy.context.active_object; obj.name = name
    for v in obj.data.vertices:
        p = v.co
        v.co = Vector(tuple((1 if c >= 0 else -1) * abs(c)**exponent for c in p))
    obj.scale = radii
    obj.rotation_euler = rot
    return _finish(obj, material, parent)

def sphere(name, center, radii, material, parent=None, rot=(0,0,0)):
    bpy.ops.mesh.primitive_uv_sphere_add(segments=40, ring_count=28, radius=1.0, location=center)
    obj = bpy.context.active_object; obj.name = name
    obj.scale = radii; obj.rotation_euler = rot
    return _finish(obj, material, parent)

def cylinder(name, center, r1, r2, depth, material, parent=None, rot=(0,0,0), scale_xy=(1,1)):
    bpy.ops.mesh.primitive_cone_add(vertices=40, radius1=r1, radius2=r2, depth=depth, location=center)
    obj = bpy.context.active_object; obj.name = name
    obj.rotation_euler = rot; obj.scale = (scale_xy[0], scale_xy[1], 1)
    return _finish(obj, material, parent)

def box(name, center, size, material, parent=None, rot=(0,0,0)):
    bpy.ops.mesh.primitive_cube_add(location=center)
    obj = bpy.context.active_object; obj.name = name
    obj.dimensions = size; obj.rotation_euler = rot
    bev = obj.modifiers.new('bev', 'BEVEL'); bev.width = min(size)*0.32; bev.segments = 3
    return _finish(obj, material, parent)

def torus(name, center, major, minor, material, parent=None, rot=(0,0,0), scale=(1,1,1)):
    bpy.ops.mesh.primitive_torus_add(major_segments=40, minor_segments=12,
        major_radius=major, minor_radius=minor, location=center)
    obj = bpy.context.active_object; obj.name = name
    obj.rotation_euler = rot; obj.scale = scale
    return _finish(obj, material, parent)

def segment(name, a, b, r, material, parent=None):
    a, b = Vector(a), Vector(b)
    mid = (a+b)/2; d = b-a; length = d.length
    bpy.ops.mesh.primitive_uv_sphere_add(segments=32, ring_count=20, radius=1.0, location=mid)
    obj = bpy.context.active_object; obj.name = name
    obj.scale = (r, r, length/2 + r*0.55)
    obj.rotation_mode = 'QUATERNION'
    obj.rotation_quaternion = Vector((0,0,1)).rotation_difference(d.normalized())
    return _finish(obj, material, parent)

def curve(name, points, bevel, material, parent=None):
    cu = bpy.data.curves.new(name, 'CURVE'); cu.dimensions = '3D'
    cu.bevel_depth = bevel; cu.bevel_resolution = 3
    sp = cu.splines.new('BEZIER'); sp.bezier_points.add(len(points)-1)
    for bp, co in zip(sp.bezier_points, points):
        bp.co = co; bp.handle_left_type = 'AUTO'; bp.handle_right_type = 'AUTO'
    obj = bpy.data.objects.new(name, cu)
    bpy.context.collection.objects.link(obj)
    return _finish(obj, material, parent, smooth=False)

def empty(name, loc, parent=None):
    e = bpy.data.objects.new(name, None)
    e.empty_display_type = 'PLAIN_AXES'; e.empty_display_size = 0.08
    e.location = loc
    bpy.context.collection.objects.link(e)
    if parent:
        bpy.context.view_layer.update()
        e.parent = parent
        e.matrix_parent_inverse = parent.matrix_world.inverted()
    return e

# ---------- character builder ----------
# Proporsi terukur (unit): total ~2.0; kepala h 0.96 (47%), lebar 0.92;
# badan lebar 0.66; kaki+sepatu 0.34. Depan = -Y.
POSES = {
    'down':  ((0.44, 0.0, 0.70), (0.46, -0.02, 0.46)),
    'wave':  ((0.50, -0.05, 1.02), (0.56, -0.08, 1.34)),
    'wand':  ((0.46, -0.22, 0.86), (0.42, -0.48, 1.10)),
    'point': ((0.48, -0.18, 0.92), (0.52, -0.44, 0.98)),
    'hold':  ((0.42, -0.20, 0.66), (0.24, -0.38, 0.60)),
}

def build_character(cfg):
    name = cfg['id']
    skin = mat(name+'_skin', C(cfg.get('skin', '#e8a06a')), 0.55)
    skin_dark = mat(name+'_skind', tuple(c*0.82 for c in C(cfg.get('skin', '#e8a06a'))), 0.6)
    hair_m = mat(name+'_hair', C(cfg.get('hair_color', '#2b1c12')), 0.5)
    top_m = cfg['top_mat']; bottom_m = cfg.get('bottom_mat', top_m)
    shoe_m = mat(name+'_shoe', C(cfg.get('shoe', '#4a2e1c')), 0.5)
    dark = mat('dark_brown', C('#1c1008'), 0.35)
    white = mat('white', C('#ffffff'), 0.4)

    root = empty(name+'_root', (0, 0, 0))
    hips = empty(name+'_hips', (0, 0, 0.36), root)
    torso_p = empty(name+'_torso', (0, 0, 0.62), hips)
    head_p = empty(name+'_head', (0, 0, 1.12), torso_p)
    parts = {'root': root, 'head': head_p}

    # --- kaki + sepatu ---
    for s, sname in ((1, 'R'), (-1, 'L')):
        hip = empty(f'{name}_hip{sname}', (0.15*s, 0, 0.38), hips)
        knee = empty(f'{name}_knee{sname}', (0.16*s, -0.01, 0.24), hip)
        segment(f'{name}_leg{sname}', (0.15*s, 0, 0.40), (0.16*s, -0.01, 0.22), 0.095,
                cfg.get('leg_mat', bottom_m), hip)
        if cfg.get('socks'):
            segment(f'{name}_sock{sname}', (0.16*s, -0.01, 0.24), (0.16*s, -0.02, 0.13), 0.082,
                    mat(name+'_sock', C(cfg['socks']), 0.7), knee)
            torus(f'{name}_sockband{sname}', (0.16*s, -0.015, 0.20), 0.082, 0.02,
                  mat(name+'_sockb', C('#c22a2a'), 0.7), knee)
        superellipsoid(f'{name}_shoe{sname}', (0.16*s, -0.05, 0.075), (0.115, 0.175, 0.075),
                       shoe_m, knee, exponent=0.7)
        parts['hip'+sname] = hip; parts['knee'+sname] = knee

    # --- badan / kostum bawah ---
    if cfg.get('skirt'):
        cylinder(name+'_skirt', (0, 0, 0.50), cfg['skirt'][1], cfg['skirt'][0], 0.46,
                 bottom_m, hips, scale_xy=(1, 0.82))
        if cfg.get('polka'):
            dot_m = mat(name+'_dot', C('#ffffff'), 0.6)
            for row, z in enumerate((0.38, 0.50, 0.62)):
                r = cfg['skirt'][1] - (z-0.27)*0.22
                for i in range(9):
                    ang = math.radians(-115 + i*28 + row*14)
                    x, y = r*math.sin(ang), -r*0.82*math.cos(ang)
                    sphere(f'{name}_dot{row}_{i}', (x, y, z), (0.035, 0.018, 0.035), dot_m, hips)
    if cfg.get('sarung'):
        cylinder(name+'_sarung', (0, 0, 0.42), 0.34, 0.30, 0.40,
                 mat(name+'_sarung', C('#1f8a7a'), 0.7, pattern='stripes', color2=C('#bfe8dd')),
                 hips, scale_xy=(1, 0.8))
    superellipsoid(name+'_torso', (0, 0, 0.70), (0.335, 0.265, 0.38), top_m, torso_p, exponent=0.68)
    if cfg.get('cloak'):
        superellipsoid(name+'_cloak', (0, 0.24, 0.62), (0.36, 0.10, 0.52),
                       mat(name+'_cloak', C(cfg['cloak']), 0.75), torso_p, exponent=0.8)
    if cfg.get('belt'):
        torus(name+'_belt', (0, 0, 0.52), 0.315, 0.045, mat(name+'_belt', C(cfg['belt']), 0.5),
              torso_p, scale=(1, 0.82, 0.7))
        box(name+'_buckle', (0, -0.285, 0.52), (0.11, 0.03, 0.08),
            mat(name+'_buckle', C('#e8b84b'), 0.35), torso_p)
    if cfg.get('collar'):
        torus(name+'_collar', (0, -0.02, 1.02), 0.20, 0.05,
              mat(name+'_collar', C(cfg['collar']), 0.6), torso_p, scale=(1, 0.85, 0.65))
    if cfg.get('buttons'):
        for i, z in enumerate((0.92, 0.80, 0.68)):
            sphere(f'{name}_btn{i}', (0, -0.272, z), (0.022, 0.014, 0.022),
                   mat(name+'_btn', C(cfg['buttons']), 0.4), torso_p)
    if cfg.get('placket'):
        box(name+'_placket', (0.07, -0.258, 0.80), (0.035, 0.02, 0.34),
            mat(name+'_placket', C(cfg['placket']), 0.65), torso_p)
        box(name+'_pocket', (0.16, -0.245, 0.82), (0.11, 0.025, 0.12),
            mat(name+'_pocket', C(cfg['placket']), 0.65), torso_p)
    if cfg.get('tie'):
        sphere(name+'_tieknot', (0, -0.26, 0.99), (0.04, 0.03, 0.045),
               mat(name+'_tie', C(cfg['tie']), 0.55), torso_p)
        cylinder(name+'_tie', (0, -0.275, 0.82), 0.055, 0.028, 0.30,
                 mat(name+'_tie2', C(cfg['tie']), 0.55), torso_p, scale_xy=(1, 0.35))
    if cfg.get('apron'):
        ap = mat(name+'_apron', C(cfg['apron']), 0.65)
        ap_d = mat(name+'_aprond', tuple(c*0.78 for c in C(cfg['apron'])), 0.65)
        superellipsoid(name+'_apronbib', (0, -0.235, 0.90), (0.20, 0.055, 0.17), ap, torso_p, exponent=0.7)
        superellipsoid(name+'_apronpanel', (0, -0.235, 0.62), (0.265, 0.06, 0.30), ap, torso_p, exponent=0.7)
        superellipsoid(name+'_apronpocketb', (0, -0.298, 0.52), (0.115, 0.018, 0.095), ap_d, torso_p, exponent=0.7)
        superellipsoid(name+'_apronpocket', (0, -0.305, 0.52), (0.10, 0.018, 0.082), ap, torso_p, exponent=0.7)
        for s in (1, -1):
            segment(f'{name}_strap{s}', (0.16*s, -0.22, 1.04), (0.10*s, -0.26, 0.92), 0.028, ap, torso_p)
    if cfg.get('sash'):
        box(name+'_sash', (0, -0.26, 0.72), (0.09, 0.025, 0.62),
            mat(name+'_sash', C(cfg['sash']), 0.6), torso_p, rot=(0, math.radians(38), 0))
    if cfg.get('badge'):
        cylinder(name+'_badge', (0.15, -0.27, 0.90), 0.055, 0.055, 0.025,
                 mat(name+'_badge', C(cfg['badge']), 0.35), torso_p, rot=(math.radians(90), 0, 0))
        cylinder(name+'_badgein', (0.15, -0.285, 0.90), 0.032, 0.032, 0.012,
                 mat(name+'_badgein', C(cfg.get('badge_inner', '#ffffff')), 0.35), torso_p,
                 rot=(math.radians(90), 0, 0))

    # --- lengan ---
    sleeve_m = cfg.get('sleeve_mat', top_m)
    for s, sname in ((1, 'R'), (-1, 'L')):
        pose = cfg.get('pose_r' if s == 1 else 'pose_l', 'down')
        elbow_c, hand_c = POSES[pose]
        elbow_c = (elbow_c[0]*s, elbow_c[1], elbow_c[2])
        hand_c = (hand_c[0]*s, hand_c[1], hand_c[2])
        shoulder = empty(f'{name}_shoulder{sname}', (0.32*s, 0, 0.94), torso_p)
        elbow = empty(f'{name}_elbow{sname}', elbow_c, shoulder)
        segment(f'{name}_upperarm{sname}', (0.30*s, 0, 0.96), elbow_c, 0.10, sleeve_m, shoulder)
        segment(f'{name}_forearm{sname}', elbow_c, hand_c, 0.082,
                sleeve_m if cfg.get('long_sleeve', True) else skin, elbow)
        sphere(f'{name}_hand{sname}', hand_c, (0.085, 0.08, 0.09), skin, elbow)
        parts['shoulder'+sname] = shoulder; parts['elbow'+sname] = elbow
        parts['hand'+sname+'_pos'] = hand_c

    # --- kepala ---
    superellipsoid(name+'_head', (0, 0, 1.52), (0.46, 0.40, 0.48), skin, head_p, exponent=0.72)
    for s in (1, -1):
        if not cfg.get('no_ears'):
            sphere(f'{name}_ear{s}', (0.455*s, 0.02, 1.50), (0.055, 0.065, 0.095), skin, head_p)
    # blush
    blush_m = mat(name+'_blush', C('#f08a4b'), 0.8, alpha=0.5)
    for s in (1, -1):
        sphere(f'{name}_blush{s}', (0.30*s, -0.335, 1.40), (0.095, 0.025, 0.055), blush_m, head_p)
    # mata
    eye_type = cfg.get('eyes', 'oval')
    for s in (1, -1):
        ex = 0.175*s
        if eye_type == 'big':
            sphere(f'{name}_eyew{s}', (ex, -0.375, 1.58), (0.085, 0.045, 0.10), white, head_p)
            sphere(f'{name}_eye{s}', (ex, -0.41, 1.58), (0.045, 0.03, 0.055), dark, head_p)
            sphere(f'{name}_hl{s}', (ex-0.018*s, -0.435, 1.615), (0.016, 0.01, 0.016), white, head_p)
        elif eye_type == 'happy':
            curve(f'{name}_eye{s}', [(ex-0.06*s, -0.395, 1.56), (ex, -0.415, 1.615), (ex+0.06*s, -0.395, 1.56)],
                  0.016, dark, head_p)
        elif eye_type == 'closed':
            curve(f'{name}_eye{s}', [(ex-0.06*s, -0.395, 1.59), (ex, -0.41, 1.555), (ex+0.06*s, -0.395, 1.59)],
                  0.014, dark, head_p)
        else:
            sphere(f'{name}_eye{s}', (ex, -0.385, 1.57), (0.062, 0.035, 0.085), dark, head_p)
            sphere(f'{name}_hl{s}', (ex-0.018*s, -0.41, 1.605), (0.016, 0.01, 0.02), white, head_p)
            if cfg.get('lashes'):
                for i, dx in enumerate((-0.045, 0, 0.045)):
                    segment(f'{name}_lash{s}_{i}', (ex+dx*s, -0.40, 1.635),
                            (ex+(dx+0.02)*s, -0.415, 1.675), 0.008, dark, head_p)
        # alis
        brow_y = 1.71 + cfg.get('brow_raise', 0)
        tilt = cfg.get('brow_tilt', 0) * s
        curve(f'{name}_brow{s}', [(ex-0.075*s, -0.385, brow_y+tilt), (ex, -0.405, brow_y+0.02),
                                  (ex+0.075*s, -0.385, brow_y-tilt)], 0.013,
              mat(name+'_brow', C(cfg.get('brow_color', '#3a2415')), 0.6), head_p)
    if cfg.get('glasses'):
        gm = mat(name+'_glasses', C('#333333'), 0.35)
        for s in (1, -1):
            torus(f'{name}_glass{s}', (0.175*s, -0.415, 1.57), 0.115, 0.013, gm, head_p,
                  rot=(math.radians(90), 0, 0))
            segment(f'{name}_temple{s}', (0.29*s, -0.40, 1.60), (0.45*s, 0.0, 1.56), 0.011, gm, head_p)
        segment(name+'_bridge', (-0.06, -0.42, 1.60), (0.06, -0.42, 1.60), 0.011, gm, head_p)
    # hidung + mulut
    sphere(name+'_nose', (0, -0.41, 1.465), (0.03, 0.028, 0.04), skin_dark, head_p)
    mouth = cfg.get('mouth', 'smile')
    lip = mat(name+'_lip', C(cfg.get('lip', '#8a4a2a')), 0.5)
    if mouth == 'smile':
        curve(name+'_mouth', [(-0.08, -0.385, 1.345), (0, -0.41, 1.29), (0.08, -0.385, 1.345)],
              0.014, lip, head_p)
    elif mouth == 'open':
        sphere(name+'_mouth', (0, -0.395, 1.335), (0.065, 0.035, 0.075), mat('mouth_in', C('#6e2a22'), 0.5), head_p)
        sphere(name+'_tongue', (0, -0.415, 1.30), (0.04, 0.02, 0.03), mat('tongue', C('#e87a7a'), 0.5), head_p)
    elif mouth == 'o':
        torus(name+'_mouth', (0, -0.405, 1.34), 0.04, 0.016, lip, head_p, rot=(math.radians(90), 0, 0))
    elif mouth == 'laugh':
        sphere(name+'_mouth', (0, -0.39, 1.33), (0.095, 0.04, 0.085), mat('mouth_in', C('#6e2a22'), 0.5), head_p)
        box(name+'_teeth', (0, -0.42, 1.385), (0.13, 0.02, 0.045), white, head_p)
        sphere(name+'_tongue', (0, -0.42, 1.29), (0.055, 0.02, 0.035), mat('tongue', C('#e87a7a'), 0.5), head_p)
    elif mouth == 'sad':
        curve(name+'_mouth', [(-0.07, -0.39, 1.31), (0, -0.41, 1.355), (0.07, -0.39, 1.31)],
              0.014, lip, head_p)
    if cfg.get('mole'):
        sphere(name+'_mole', (0.27, -0.37, 1.34), (0.016, 0.01, 0.016), dark, head_p)
    if cfg.get('mustache'):
        mm = mat(name+'_mustache', C(cfg['mustache']), 0.65)
        for s in (1, -1):
            sphere(f'{name}_must{s}', (0.078*s, -0.405, 1.425), (0.088, 0.032, 0.03), mm, head_p,
                   rot=(0, 0, math.radians(-14*s)))
    if cfg.get('beard'):
        bm = mat(name+'_beard', C(cfg['beard']), 0.8)
        torus(name+'_beard', (0, -0.10, 1.30), 0.30, 0.115, bm, head_p,
              rot=(math.radians(78), 0, 0), scale=(1.15, 1, 1))
        sphere(name+'_chinbeard', (0, -0.28, 1.17), (0.165, 0.11, 0.13), bm, head_p)
        for s in (1, -1):
            sphere(f'{name}_sideburn{s}', (0.42*s, -0.05, 1.38), (0.09, 0.10, 0.20), bm, head_p)

    # --- rambut / penutup kepala ---
    style = cfg.get('headwear', 'short')
    if style == 'short':
        superellipsoid(name+'_hair', (0, 0.10, 1.64), (0.475, 0.42, 0.46), hair_m, head_p, exponent=0.72)
        for i, dx in enumerate((-0.24, 0, 0.24)):
            sphere(f'{name}_fringe{i}', (dx, -0.315, 1.90), (0.16, 0.09, 0.095), hair_m, head_p)
    elif style == 'spiky':
        superellipsoid(name+'_hair', (0, 0.10, 1.66), (0.475, 0.42, 0.44), hair_m, head_p, exponent=0.72)
        for i, (dx, dz, tilt) in enumerate(((-0.28, 2.02, 25), (-0.10, 2.12, 8), (0.10, 2.12, -8), (0.28, 2.02, -25))):
            cylinder(f'{name}_spike{i}', (dx, 0.02, dz), 0.11, 0.015, 0.30, hair_m, head_p,
                     rot=(0, math.radians(tilt), 0))
    elif style == 'bob':
        superellipsoid(name+'_hair', (0, 0.12, 1.60), (0.49, 0.44, 0.52), hair_m, head_p, exponent=0.72)
        for s in (1, -1):
            superellipsoid(f'{name}_bobside{s}', (0.455*s, 0.08, 1.32), (0.09, 0.18, 0.28), hair_m, head_p, exponent=0.8)
        sphere(name+'_fringe', (0, -0.32, 1.90), (0.34, 0.12, 0.14), hair_m, head_p)
    elif style == 'long':
        superellipsoid(name+'_hair', (0, 0.12, 1.62), (0.49, 0.44, 0.52), hair_m, head_p, exponent=0.72)
        superellipsoid(name+'_hairback', (0, 0.30, 1.05), (0.42, 0.15, 0.58), hair_m, head_p, exponent=0.8)
        for s in (1, -1):
            segment(f'{name}_strand{s}', (0.43*s, -0.10, 1.55), (0.40*s, -0.16, 0.95), 0.085, hair_m, head_p)
        sphere(name+'_fringe', (0, -0.32, 1.90), (0.34, 0.12, 0.14), hair_m, head_p)
    elif style == 'bun':
        superellipsoid(name+'_hair', (0, 0.12, 1.64), (0.48, 0.43, 0.48), hair_m, head_p, exponent=0.72)
        sphere(name+'_bun', (0, 0.18, 2.08), (0.17, 0.17, 0.17), hair_m, head_p)
        torus(name+'_bunband', (0, 0.18, 2.0), 0.13, 0.03, mat(name+'_bunband', C('#e8b84b'), 0.4), head_p,
              rot=(math.radians(70), 0, 0))
        sphere(name+'_fringe', (0, -0.32, 1.90), (0.34, 0.12, 0.14), hair_m, head_p)
    elif style == 'hijab':
        hm = mat(name+'_hijab', C(cfg['hijab']), 0.7)
        hm_d = mat(name+'_hijabd', tuple(c*0.85 for c in C(cfg['hijab'])), 0.7)
        superellipsoid(name+'_hijab', (0, 0.10, 1.56), (0.53, 0.47, 0.55), hm, head_p, exponent=0.72)
        cylinder(name+'_hijabdrape', (0, 0.03, 1.08), 0.44, 0.35, 0.42, hm, torso_p, scale_xy=(1, 0.85))
        if cfg.get('hijab_tail'):
            superellipsoid(name+'_hijabtail', (0.20, -0.30, 0.82), (0.13, 0.045, 0.30), hm_d, torso_p, exponent=0.75)
        superellipsoid(name+'_hijabband', (0, -0.30, 1.88), (0.36, 0.10, 0.13), hm_d, head_p, exponent=0.75)
    elif style == 'cap':
        cm = mat(name+'_cap', C(cfg.get('cap_color', '#f4f1ea')), 0.6)
        superellipsoid(name+'_hairside', (0, 0.12, 1.60), (0.47, 0.42, 0.44), hair_m, head_p, exponent=0.72)
        superellipsoid(name+'_cap', (0, 0.04, 1.90), (0.48, 0.43, 0.26), cm, head_p, exponent=0.72)
        cylinder(name+'_brim', (0, -0.47, 1.82), 0.30, 0.30, 0.035, cm, head_p, scale_xy=(1.15, 0.75))
        sphere(name+'_capbtn', (0, 0.04, 2.16), (0.05, 0.05, 0.035), cm, head_p)
    elif style == 'caping':
        sm = mat(name+'_caping', C('#e3c078'), 0.85)
        cylinder(name+'_caping', (0, 0, 1.99), 0.64, 0.10, 0.24, sm, head_p, scale_xy=(1, 0.9))
        for i, (r, z) in enumerate(((0.52, 1.93), (0.38, 1.99), (0.24, 2.05))):
            torus(f'{name}_capingring{i}', (0, 0, z), r, 0.012,
                  mat(name+'_capingd', C('#c49a4e'), 0.85), head_p, scale=(1, 0.9, 0.5))
    elif style == 'peci':
        superellipsoid(name+'_hairside', (0, 0.12, 1.60), (0.47, 0.42, 0.44), hair_m, head_p, exponent=0.72)
        cylinder(name+'_peci', (0, 0.03, 1.94), 0.43, 0.40, 0.32,
                 mat(name+'_peci', C('#1c1c20'), 0.55), head_p, scale_xy=(1, 0.88))
    elif style == 'helmet':
        hm = mat(name+'_helmet', C(cfg.get('helmet_color', '#f2c230')), 0.35)
        superellipsoid(name+'_helmet', (0, 0.09, 1.62), (0.53, 0.48, 0.53), hm, head_p, exponent=0.72)
        superellipsoid(name+'_visor', (0, -0.40, 1.78), (0.39, 0.10, 0.15),
                       mat(name+'_visor', C('#2e3d4d'), 0.15, alpha=0.85), head_p, exponent=0.75)
        for s in (1, -1):
            sphere(f'{name}_earcover{s}', (0.50*s, 0.02, 1.42), (0.07, 0.12, 0.16), hm, head_p)
        superellipsoid(name+'_helmetstripe', (0, 0.06, 2.10), (0.10, 0.34, 0.06),
            mat(name+'_hstripe', C('#2e3d4d'), 0.4), head_p, exponent=0.8)
    elif style == 'wizard':
        wm = mat(name+'_wizard', C(cfg.get('wizard_color', '#4b3a7a')), 0.65)
        superellipsoid(name+'_hairside', (0, 0.12, 1.60), (0.47, 0.42, 0.44), hair_m, head_p, exponent=0.72)
        cylinder(name+'_wizardbrim', (0, 0, 1.88), 0.58, 0.58, 0.05, wm, head_p, scale_xy=(1, 0.92))
        cylinder(name+'_wizardcone', (0.05, 0.02, 2.22), 0.40, 0.03, 0.72, wm, head_p,
                 rot=(0, math.radians(-10), 0), scale_xy=(1, 0.9))
        torus(name+'_wizardband', (0, 0, 1.96), 0.40, 0.04,
              mat(name+'_wizardband', C('#e8b84b'), 0.4), head_p, scale=(1, 0.9, 0.6))
        sphere(name+'_wizardstar', (0.16, -0.30, 2.18), (0.05, 0.02, 0.05),
               mat(name+'_wstar', C('#ffd94d'), 0.3, emission=C('#ffcf3d')), head_p)
    if cfg.get('mask'):
        mm = mat(name+'_mask', C('#cfe4ea'), 0.75)
        superellipsoid(name+'_mask', (0, -0.365, 1.345), (0.25, 0.075, 0.155), mm, head_p, exponent=0.7)
        for i, z in enumerate((1.40, 1.345, 1.29)):
            box(f'{name}_maskpleat{i}', (0, -0.438, z), (0.38, 0.012, 0.014),
                mat(name+'_maskd', C('#a9c6d2'), 0.75), head_p)
        for s in (1, -1):
            curve(f'{name}_maskstrap{s}', [(0.24*s, -0.36, 1.40), (0.44*s, -0.15, 1.48), (0.47*s, 0.02, 1.52)],
                  0.011, white, head_p)
    if cfg.get('wand'):
        hand = parts['handR_pos']
        tip = (hand[0]+0.10, hand[1]-0.28, hand[2]+0.42)
        segment(name+'_wand', (hand[0], hand[1]+0.06, hand[2]-0.08), tip, 0.028,
                mat(name+'_wand', C('#6e4525'), 0.5), parts['elbowR'])
        sphere(name+'_wandtip', tip, (0.055, 0.055, 0.055),
               mat(name+'_wandtip', C(cfg['wand']), 0.25, emission=C(cfg['wand'])), parts['elbowR'])
    parts['cfg'] = cfg
    return parts

# ---------- konfigurasi 8 peran referensi + cast Aksa ----------
def M(name, hexs, **kw): return mat(name, C(hexs), **kw)

CHARACTERS = [
 dict(id='tukang_bakso', label='Tukang bakso', skin='#e8a06a', headwear='cap', mustache='#2b1c12',
      top_mat=M('bakso_shirt', '#f6f2ea', rough=0.7), bottom_mat=M('bakso_pants', '#5a4632'),
      apron='#d92b20', collar='#e8e2d4', shoe='#6e4525'),
 dict(id='bu_guru', label='Bu guru', skin='#f0b183', headwear='hijab', hijab='#5b8fd6', hijab_tail=True,
      glasses=True, no_ears=True, lip='#c25a6a',
      top_mat=mat('guru_batik', C('#d9a441'), 0.7, pattern='batik', color2=C('#8a5a1e')),
      bottom_mat=M('guru_skirt', '#3a3630'), skirt=(0.30, 0.43), shoe='#2e2a26'),
 dict(id='kakek_petani', label='Kakek petani', skin='#d98e54', headwear='caping', beard='#f2ede2',
      mustache='#f2ede2', brow_color='#e8e2d4',
      top_mat=M('petani_shirt', '#57b83e', rough=0.7), bottom_mat=M('petani_pants', '#4a3a28'),
      placket='#bfe8b0', shoe='#6e4525'),
 dict(id='anak_sd', label='Anak SD', skin='#f2b98a', headwear='short', eyes='big',
      top_mat=M('sd_shirt', '#f8f6f0', rough=0.7), bottom_mat=M('sd_shorts', '#7a2a2a'),
      leg_mat=M('sd_leg', '#7a2a2a'), socks='#f4f4f4', tie='#c22a2a', collar='#e8e2d4',
      badge='#e8b84b', shoe='#26221e'),
 dict(id='hijab_pink', label='Hijab pink', skin='#f0b183', headwear='hijab', hijab='#ef8fb8',
      no_ears=True, mole=True, lip='#c25a6a', sash='#3a3630',
      top_mat=M('pink_top', '#ef8fb8', rough=0.7), bottom_mat=M('pink_skirt', '#5b8fd6'),
      skirt=(0.30, 0.43), polka=True, shoe='#4a2e1c'),
 dict(id='pria_peci', label='Pria peci', skin='#e8a06a', headwear='peci', glasses=True,
      mustache='#2b1c12', top_mat=M('peci_shirt', '#f6f2ea', rough=0.7),
      bottom_mat=M('peci_leg', '#3a3630'), sarung=True, placket='#d8d2c2', shoe='#6e4525'),
 dict(id='perempuan_apron', label='Perempuan apron', skin='#f2b98a', headwear='bob',
      hair_color='#5a3a22', lashes=True, lip='#d96a7a',
      top_mat=M('apron_shirt', '#d92b20', rough=0.7), bottom_mat=M('apron_pants', '#33507a'),
      apron='#f2e4c8', collar='#b81f16', shoe='#4a2e1c'),
 dict(id='ojol', label='Ojol', skin='#c97e46', headwear='helmet', mask=True, no_ears=True,
      top_mat=M('ojol_jacket', '#e8542a', rough=0.6), bottom_mat=M('ojol_pants', '#2e2a26'),
      sash='#26221e', placket='#26221e', shoe='#26221e'),
 # --- cast Anti-Sihir Aksa ---
 dict(id='aksa', label='Aksa', skin='#eeb287', headwear='short', hair_color='#241812',
      pose_r='wand', wand='#ffd94d',
      top_mat=M('aksa_robe', '#2e3a5c', rough=0.7), bottom_mat=M('aksa_robe2', '#232c46'),
      skirt=(0.32, 0.44), cloak='#1c2438', belt='#6e4525', collar='#e8b84b',
      badge='#1c1c20', badge_inner='#ffffff', shoe='#3a2a1c'),
 dict(id='liora', label='Liora', skin='#f6c49a', headwear='bun', hair_color='#7a4a22',
      lashes=True, lip='#d96a7a', pose_r='wave',
      top_mat=M('liora_robe', '#f2e8d8', rough=0.65), bottom_mat=M('liora_dress', '#e8b84b'),
      skirt=(0.30, 0.46), cloak='#d9a441', belt='#b8862e', collar='#e8b84b',
      badge='#ffd94d', badge_inner='#fff6d8', shoe='#8a5a2e'),
 dict(id='darian', label='Darian', skin='#e8a06a', headwear='spiky', hair_color='#3a1c10',
      pose_r='point',
      top_mat=M('darian_robe', '#a52a20', rough=0.7), bottom_mat=M('darian_robe2', '#7c1f16'),
      skirt=(0.32, 0.44), cloak='#5e150e', belt='#2e2a26', collar='#f2c230',
      badge='#f2c230', badge_inner='#a52a20', shoe='#2e2a26'),
 dict(id='sinta', label='Sinta', skin='#f0b183', headwear='long', hair_color='#1c2a3a',
      lashes=True, lip='#c25a6a', pose_l='hold',
      top_mat=M('sinta_robe', '#2a6ea5', rough=0.7), bottom_mat=M('sinta_robe2', '#1f5580'),
      skirt=(0.30, 0.46), cloak='#173f5e', belt='#bfe0f2', collar='#bfe0f2',
      badge='#7ac2e8', badge_inner='#ffffff', shoe='#23405c'),
 dict(id='guru_mahesa', label='Guru Mahesa', skin='#d98e54', headwear='wizard', beard='#e8e2d4',
      mustache='#e8e2d4', brow_color='#e8e2d4', glasses=True, pose_r='hold',
      top_mat=M('mahesa_robe', '#4b3a7a', rough=0.75), bottom_mat=M('mahesa_robe2', '#382a5c'),
      skirt=(0.34, 0.48), cloak='#2c2048', belt='#e8b84b', collar='#e8b84b',
      badge='#e8b84b', badge_inner='#4b3a7a', shoe='#2c2048'),
]

EXPRESSIONS = [
 dict(id='expr_senyum', label='Senyum', mouth='smile'),
 dict(id='expr_bicara', label='Bicara', mouth='open', brow_raise=0.02),
 dict(id='expr_kaget', label='Kaget', mouth='o', eyes='big', brow_raise=0.06),
 dict(id='expr_tertawa', label='Tertawa', mouth='laugh', eyes='happy'),
 dict(id='expr_sedih', label='Sedih', mouth='sad', brow_tilt=0.055),
 dict(id='expr_marah', label='Marah', mouth='sad', brow_tilt=-0.075),
]

# ---------- lighting & camera ----------
def setup_studio():
    sun_d = bpy.data.lights.new('sun', 'SUN'); sun_d.energy = 1.6; sun_d.angle = 0.5
    sun = bpy.data.objects.new('sun', sun_d); bpy.context.collection.objects.link(sun)
    sun.rotation_euler = (math.radians(52), math.radians(8), math.radians(-32))
    key_d = bpy.data.lights.new('key', 'AREA'); key_d.energy = 90; key_d.shape = 'DISK'; key_d.size = 3.2
    key = bpy.data.objects.new('key', key_d); bpy.context.collection.objects.link(key)
    key.location = (-2.6, -4.2, 3.4); key.rotation_euler = (math.radians(62), 0, math.radians(-28))
    rim_d = bpy.data.lights.new('rim', 'AREA'); rim_d.energy = 70; rim_d.shape = 'DISK'; rim_d.size = 2.6
    rim = bpy.data.objects.new('rim', rim_d); bpy.context.collection.objects.link(rim)
    rim.location = (2.8, 2.6, 3.2); rim.rotation_euler = (math.radians(115), 0, math.radians(140))
    # shadow catcher
    bpy.ops.mesh.primitive_plane_add(size=14, location=(0, 0, 0))
    ground = bpy.context.active_object; ground.name = 'shadow_catcher'
    ground.is_shadow_catcher = True
    cam_d = bpy.data.cameras.new('cam'); cam_d.lens = 52
    cam = bpy.data.objects.new('cam', cam_d); bpy.context.collection.objects.link(cam)
    scene.camera = cam
    return cam

def aim(cam, loc, target):
    cam.location = loc
    d = Vector(target) - Vector(loc)
    cam.rotation_euler = d.to_track_quat('-Z', 'Y').to_euler()

def render_to(path, res_x, res_y, samples=24):
    scene.render.resolution_x = res_x; scene.render.resolution_y = res_y
    scene.render.resolution_percentage = 100
    scene.cycles.samples = samples
    scene.render.filepath = path
    bpy.ops.render.render(write_still=True)
    print('RENDERED', path)

def set_visible(parts_list, active):
    for p in parts_list:
        hide = p is not active
        for obj in p['root'].children_recursive:
            obj.hide_render = hide
        p['root'].hide_render = hide

# ---------- lingkungan sekolah sihir (hero) ----------
def build_school():
    env = empty('sekolah_sihir', (0, 0, 0))
    stone = mat('stone', C('#b8a88e'), 0.9); stone_d = mat('stone_d', C('#97876c'), 0.9)
    cream = mat('cream', C('#f0e2c8'), 0.85); roof = mat('roof', C('#5c4a8a'), 0.8)
    wood = mat('wood', C('#7a5230'), 0.85); leaf = mat('leaf', C('#4e8a3e'), 0.9)
    leaf2 = mat('leaf2', C('#67a34e'), 0.9); grass = mat('grass', C('#6fae52'), 0.95)
    glow = mat('window_glow', C('#f2c268'), 0.4, emission=C('#e8a83e'))
    glow.node_tree.nodes['Principled BSDF'].inputs['Emission Strength'].default_value = 0.65
    # tanah & halaman
    cylinder('tanah', (0, 2.5, -0.06), 16, 16, 0.12, grass, env, scale_xy=(1, 0.8))
    cylinder('halaman', (0, 0.8, 0.005), 3.4, 3.4, 0.03, stone, env, scale_xy=(1, 0.75))
    for i in range(5):
        cylinder(f'paving{i}', (0, -1.9+i*0.85, 0.02), 0.55, 0.55, 0.03, stone_d, env, scale_xy=(1.5, 0.7))
    # bangunan utama
    box('gedung', (0, 4.6, 1.9), (5.6, 1.6, 3.8), cream, env)
    cylinder('atap', (0, 4.6, 4.35), 2.1, 0.02, 1.5, roof, env, rot=(0, 0, math.radians(45)), scale_xy=(1.55, 0.62))
    for s in (1, -1):
        cylinder(f'menara{s}', (3.1*s, 4.4, 2.2), 0.95, 1.05, 4.4, cream, env)
        cylinder(f'atapmenara{s}', (3.1*s, 4.4, 5.15), 1.25, 0.03, 1.6, roof, env)
        sphere(f'bolamenara{s}', (3.1*s, 4.4, 6.05), (0.14, 0.14, 0.14),
               mat('goldball', C('#ffd94d'), 0.3, emission=C('#ffcf3d')), env)
        box(f'jendelamenara{s}', (3.1*s, 3.42, 3.4), (0.42, 0.08, 0.8), glow, env)
        box(f'banner{s}', (1.85*s, 3.72, 2.9), (0.55, 0.06, 1.5),
            mat(f'banner{s}', C('#7a2a8a' if s > 0 else '#2a6ea5'), 0.8), env)
        sphere(f'bannerstar{s}', (1.85*s, 3.66, 3.25), (0.13, 0.03, 0.13),
               mat('bannerstar', C('#ffd94d'), 0.4, emission=C('#ffcf3d')), env)
    # pintu lengkung + jendela
    box('pintu', (0, 3.76, 1.05), (1.15, 0.12, 2.1), wood, env)
    cylinder('lengungpintu', (0, 3.76, 2.1), 0.58, 0.58, 0.12, wood, env, rot=(math.radians(90), 0, 0))
    torus('ringpintu', (0, 3.68, 2.1), 0.62, 0.07, stone_d, env, rot=(0, 0, 0))
    for x in (-2.2, -1.25, 1.25, 2.2):
        box(f'jendela{x}', (x, 3.76, 2.6), (0.55, 0.08, 1.0), glow, env)
        cylinder(f'lengkung{x}', (x, 3.76, 3.1), 0.28, 0.28, 0.08, glow, env, rot=(math.radians(90), 0, 0))
    sphere('lambang', (0, 3.7, 3.55), (0.30, 0.06, 0.30),
           mat('lambang', C('#ffd94d'), 0.3, emission=C('#ffcf3d')), env)
    # pohon, lampu, semak
    for i, (x, y, sc) in enumerate(((-4.3, 2.6, 1.15), (4.3, 2.6, 1.0), (-3.6, 0.4, 0.8), (3.7, 0.2, 0.85))):
        cylinder(f'batang{i}', (x, y, 0.75*sc), 0.13*sc, 0.17*sc, 1.5*sc, wood, env)
        for j, (dx, dy, dz, r) in enumerate(((0, 0, 1.95, 0.85), (-0.5, 0.1, 1.6, 0.6), (0.5, -0.05, 1.65, 0.62), (0.05, 0.25, 2.35, 0.55))):
            sphere(f'daun{i}_{j}', (x+dx*sc, y+dy*sc, dz*sc), (r*sc, r*sc*0.85, r*sc),
                   leaf if j % 2 == 0 else leaf2, env)
    for s in (1, -1):
        cylinder(f'tianglampu{s}', (2.35*s, -0.7, 0.85), 0.05, 0.06, 1.7,
                 mat('iron', C('#333a42'), 0.5), env)
        sphere(f'lampu{s}', (2.35*s, -0.7, 1.82), (0.17, 0.17, 0.20), glow, env)
        cylinder(f'tudunglampu{s}', (2.35*s, -0.7, 2.05), 0.28, 0.05, 0.18, roof, env)
        for j in range(3):
            sphere(f'semak{s}_{j}', ((2.9+j*0.55)*s, 1.6-j*0.5, 0.32), (0.42, 0.38, 0.34), leaf2, env)
    return env

# ---------- main ----------
def main():
    mode = sys.argv[sys.argv.index('--')+1] if '--' in sys.argv else 'all'
    cam = setup_studio()
    chars = [build_character(cfg) for cfg in CHARACTERS]
    expr_base = dict(CHARACTERS[8])  # Aksa
    exprs = []
    for e in EXPRESSIONS:
        cfg = dict(expr_base); cfg.update(e); cfg['pose_r'] = 'down'; cfg.pop('wand', None)
        exprs.append(build_character(cfg))
    all_parts = chars + exprs

    if mode in ('test', 'all'):
        set_visible(all_parts, chars[0])
        aim(cam, (0.3, -5.1, 1.45), (0, 0, 1.0))
        render_to(os.path.join(RENDER_DIR, 'test_tukang_bakso.png'), 560, 720, 24)
        if mode == 'test':
            return
    # render individu 13 karakter
    only = [x for x in os.environ.get('ONLY','').split(',') if x]
    for p in chars:
        if only and p['cfg']['id'] not in only: continue
        set_visible(all_parts, p)
        p['root'].location = (0, 0, 0); p['root'].rotation_euler = (0, 0, 0)
        aim(cam, (0.3, -5.1, 1.45), (0, 0, 1.0))
        render_to(os.path.join(RENDER_DIR, p['cfg']['id'] + '.png'), 560, 720, 24)
    # multi-sudut Aksa
    aksa = chars[8]
    if only and 'angles' not in only:
        pass
    else:
        set_visible(all_parts, aksa)
        for label, ang in (('depan', 0), ('tiga_perempat', 38), ('samping', 90), ('belakang', 180)):
            aksa['root'].rotation_euler = (0, 0, math.radians(ang))
            aim(cam, (0, -5.1, 1.45), (0, 0, 1.0))
            render_to(os.path.join(RENDER_DIR, f'aksa_sudut_{label}.png'), 560, 720, 24)
        aksa['root'].rotation_euler = (0, 0, 0)
    # ekspresi (close-up kepala+badan atas)
    for p in exprs:
        if only and p['cfg']['id'] not in only: continue
        set_visible(all_parts, p)
        aim(cam, (0.15, -3.6, 1.62), (0, 0, 1.42))
        render_to(os.path.join(RENDER_DIR, p['cfg']['id'] + '.png'), 520, 520, 24)

    # hero cast Aksa di sekolah sihir
    env = build_school()
    bpy.data.objects['shadow_catcher'].hide_render = True
    scene.render.film_transparent = False
    world.node_tree.nodes['Background'].inputs[0].default_value = (0.55, 0.75, 0.95, 1)
    world.node_tree.nodes['Background'].inputs[1].default_value = 0.7
    for p in all_parts:
        for obj in p['root'].children_recursive: obj.hide_render = True
        p['root'].hide_render = True
    cast_pos = {8: (0, -0.7, 0), 9: (-1.15, 0.0, 12), 10: (1.15, 0.0, -12),
                11: (-1.95, 0.8, 18), 12: (1.95, 0.8, -18)}
    for idx, (x, y, rz) in cast_pos.items():
        p = chars[idx]
        p['root'].location = (x, y, 0)
        p['root'].rotation_euler = (0, 0, math.radians(rz))
        for obj in p['root'].children_recursive: obj.hide_render = False
        p['root'].hide_render = False
    # lingkaran sihir anti-sihir di bawah Aksa
    torus('lingkaran_sihir', (0, -0.55, 0.04), 0.85, 0.035,
          mat('magic_ring', C('#ffffff'), 0.3, emission=C('#cfe8ff')), env, scale=(1, 1, 0.4))
    torus('lingkaran_sihir2', (0, -0.55, 0.04), 0.62, 0.025,
          mat('magic_ring2', C('#1c1c20'), 0.3, emission=C('#8a7aff')), env, scale=(1, 1, 0.4))
    aim(cam, (0, -13.8, 3.6), (0, 0.9, 1.8))
    render_to(os.path.expanduser('~/workspace/your_files/hero-cast-anti-sihir-aksa-chibi-3d.png'),
              1080, 1920, 32)

    # susun semua karakter untuk .blend/.glb (grid, env disembunyikan dari ekspor karakter)
    scene.render.film_transparent = True
    for obj in env.children_recursive: obj.hide_render = True
    for i, p in enumerate(chars):
        p['root'].location = ((i % 7) * 1.6 - 4.8, (i // 7) * 1.8, 0)
        p['root'].rotation_euler = (0, 0, 0)
        for obj in p['root'].children_recursive: obj.hide_render = False
        p['root'].hide_render = False
    for p in exprs:
        for obj in p['root'].children_recursive: obj.hide_render = True
        p['root'].hide_render = True
    bpy.ops.wm.save_as_mainfile(filepath=os.path.join(BASE, 'karakter-chibi-skill-dewa.blend'))
    # ekspor GLB semua karakter (tanpa env/ekspresi/lampu/kamera)
    bpy.ops.object.select_all(action='DESELECT')
    for p in chars:
        p['root'].select_set(True)
        for obj in p['root'].children_recursive: obj.select_set(True)
    bpy.ops.export_scene.gltf(filepath=os.path.join(BASE, 'karakter-chibi-skill-dewa.glb'),
                              export_format='GLB', use_selection=True)
    # ekspor GLB Aksa saja
    bpy.ops.object.select_all(action='DESELECT')
    aksa['root'].select_set(True)
    for obj in aksa['root'].children_recursive: obj.select_set(True)
    bpy.ops.export_scene.gltf(filepath=os.path.join(BASE, 'aksa-chibi-3d.glb'),
                              export_format='GLB', use_selection=True)
    tris = sum(len(o.data.polygons) for o in bpy.data.objects if o.type == 'MESH')
    print('DONE tris', tris, 'objects', len(bpy.data.objects))

main()
