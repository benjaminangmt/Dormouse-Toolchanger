"""Dormouse coupling fit coupon - Fusion generator script.

Builds a plate with two rows of test holes for the M3 dowel-pin coupling:
  row C (carriage): rounded triangle from the bed up, blending into a round entry at the top
  row T (toolplate): round + triangle at both ends, tapers, triangle land in the middle
Each row steps the hole by `step_r` PER SIDE (radius), from -n*step_r to +n*step_r; the inscribed
and entry diameters change by twice that. Labels are the per-side offset in hundredths of a mm,
matching radius-based slicer settings (OrcaSlicer 'X-Y hole compensation'): label +6 -> 0.06 mm.

To make a variant, edit DEFAULTS below and run this script in a new, empty design.
The values are also stored as `fc_*` user parameters for reference; the geometry is
built by the script, so changing a parameter afterwards does not update the model.
Run from Fusion: Utilities > Scripts and Add-Ins, or via the Fusion MCP.
"""
import math
import adsk.core, adsk.fusion

DEFAULTS = [  # name, value (mm or unitless), units, comment
    ('fc_plate_w', 96.0, 'mm', 'plate width (X)'),
    ('fc_plate_h', 40.0, 'mm', 'plate depth (Y)'),
    ('fc_plate_t', 10.0, 'mm', 'plate thickness (Z), holes go through'),
    ('fc_corner_chamfer', 4.0, 'mm', 'orientation chamfer on the -X/-Y corner'),
    ('fc_pitch', 7.5, 'mm', 'hole spacing along a row'),
    ('fc_step_r', 0.02, 'mm', 'per-side (radius) step between holes'),
    ('fc_n_each_side', 5, '', 'holes each side of nominal (5 -> -0.10..+0.10 per side)'),
    ('fc_c_inscribed', 3.00, 'mm', 'carriage: nominal inscribed diameter'),
    ('fc_c_fillet', 0.866, 'mm', 'carriage: nominal corner fillet radius'),
    ('fc_c_entry_d', 3.4, 'mm', 'carriage: nominal round entry diameter (top)'),
    ('fc_c_entry_depth', 2.0, 'mm', 'carriage: round entry depth from top'),
    ('fc_c_blend', 0.87, 'mm', 'carriage: triangle-to-round blend length'),
    ('fc_t_inscribed', 3.06, 'mm', 'toolplate: nominal inscribed diameter'),
    ('fc_t_fillet', 0.866, 'mm', 'toolplate: nominal corner fillet radius'),
    ('fc_t_entry_d', 3.4, 'mm', 'toolplate: nominal round relief diameter (both ends)'),
    ('fc_t_land', 4.0, 'mm', 'toolplate: triangle land length, centred in Z'),
    ('fc_t_taper', 0.3, 'mm', 'toolplate: taper length between round and land'),
    ('fc_row_c_y', 8.0, 'mm', 'carriage row Y position'),
    ('fc_row_t_y', -9.0, 'mm', 'toolplate row Y position'),
    ('fc_rows_x', 4.0, 'mm', 'X position of the nominal (centre) hole'),
    ('fc_label_h', 2.5, 'mm', 'offset label character height'),
    ('fc_label_gap', 5.5, 'mm', 'hole centre to label centre (Y)'),
    ('fc_marker_h', 5.0, 'mm', 'row marker (C/T) character height'),
    ('fc_engrave', 0.2, 'mm', 'engrave depth (one layer)'),
]
VERTEX_DIR_DEG = 180.0  # one triangle vertex points -X
OVERSHOOT = 0.5         # mm, tools extend past both faces for clean cuts

def cm(v_mm):
    return v_mm / 10.0

def get_params(design):
    up = design.userParameters
    vals = {}
    for name, val, units, comment in DEFAULTS:
        p = up.itemByName(name)
        if p is None:
            vi = adsk.core.ValueInput.createByString(f'{val} {units}'.strip())
            p = up.add(name, vi, units, comment)
        vals[name] = p.value * 10.0 if units == 'mm' else p.value  # back to mm
    return vals

def rounded_triangle(sk, cx, cy, r_in, rc):
    """Equilateral triangle, flats at r_in from centre, corner fillets rc. mm in, sketch in cm."""
    pts = []
    arcs = []
    for k in range(3):
        th = math.radians(VERTEX_DIR_DEG + 120 * k)
        fcx = cx + 2 * (r_in - rc) * math.cos(th)
        fcy = cy + 2 * (r_in - rc) * math.sin(th)
        def P(a):
            return adsk.core.Point3D.create(cm(fcx + rc * math.cos(a)), cm(fcy + rc * math.sin(a)), 0)
        a0, a1 = th - math.radians(60), th + math.radians(60)
        arc = sk.sketchCurves.sketchArcs.addByThreePoints(P(a0), P(th), P(a1))
        arcs.append((arc, P(a0), P(a1)))
    def nearest(arc, p):
        s, e = arc.startSketchPoint, arc.endSketchPoint
        return s if s.geometry.distanceTo(p) < e.geometry.distanceTo(p) else e
    for k in range(3):
        arc, _, p_end = arcs[k]
        nxt, p_start_next, _ = arcs[(k + 1) % 3]
        sk.sketchCurves.sketchLines.addByTwoPoints(nearest(arc, p_end), nearest(nxt, p_start_next))

def plane_at(root, z_mm, cache):
    key = round(z_mm, 6)
    if key not in cache:
        pi = root.constructionPlanes.createInput()
        pi.setByOffset(root.xYConstructionPlane, adsk.core.ValueInput.createByReal(cm(z_mm)))
        pl = root.constructionPlanes.add(pi)
        pl.name = f'fc_z_{z_mm:.3f}'
        pl.isLightBulbOn = False
        cache[key] = pl
    return cache[key]

def profiles_by_hole(sk, centres):
    """Return profiles ordered to match centres (mm), matched by area centroid."""
    out = []
    profs = [sk.profiles.item(i) for i in range(sk.profiles.count)]
    for (x, y) in centres:
        best = min(profs, key=lambda p: (p.areaProperties().centroid.x - cm(x)) ** 2 + (p.areaProperties().centroid.y - cm(y)) ** 2)
        out.append(best)
    return out

def extrude_each(root, sk, centres, length_mm):
    bodies = []
    for prof in profiles_by_hole(sk, centres):
        f = root.features.extrudeFeatures.addSimple(prof, adsk.core.ValueInput.createByReal(cm(length_mm)),
                                                    adsk.fusion.FeatureOperations.NewBodyFeatureOperation)
        bodies += [f.bodies.item(i) for i in range(f.bodies.count)]
    return bodies

def loft_each(root, sk_a, sk_b, centres):
    bodies = []
    for pa, pb in zip(profiles_by_hole(sk_a, centres), profiles_by_hole(sk_b, centres)):
        li = root.features.loftFeatures.createInput(adsk.fusion.FeatureOperations.NewBodyFeatureOperation)
        li.loftSections.add(pa)
        li.loftSections.add(pb)
        li.isSolid = True
        f = root.features.loftFeatures.add(li)
        bodies += [f.bodies.item(i) for i in range(f.bodies.count)]
    return bodies

def run(_context: str):
    app = adsk.core.Application.get()
    design = adsk.fusion.Design.cast(app.activeProduct)
    design.designType = adsk.fusion.DesignTypes.ParametricDesignType
    root = design.rootComponent
    P = get_params(design)
    planes = {}
    T = P['fc_plate_t']
    lo, hi = -OVERSHOOT, T + OVERSHOOT

    # plate with orientation chamfer on the -X/-Y corner
    w, h, ch = P['fc_plate_w'], P['fc_plate_h'], P['fc_corner_chamfer']
    sk = root.sketches.add(root.xYConstructionPlane); sk.name = 'fc_plate'
    poly = [(-w/2 + ch, -h/2), (w/2, -h/2), (w/2, h/2), (-w/2, h/2), (-w/2, -h/2 + ch)]
    L = sk.sketchCurves.sketchLines
    for i in range(len(poly)):
        a, b = poly[i], poly[(i + 1) % len(poly)]
        L.addByTwoPoints(adsk.core.Point3D.create(cm(a[0]), cm(a[1]), 0), adsk.core.Point3D.create(cm(b[0]), cm(b[1]), 0))
    plate = root.features.extrudeFeatures.addSimple(sk.profiles.item(0), adsk.core.ValueInput.createByReal(cm(T)),
                                                    adsk.fusion.FeatureOperations.NewBodyFeatureOperation).bodies.item(0)
    plate.name = 'fit_coupon'

    n = int(round(P['fc_n_each_side']))
    offsets = [2 * k * P['fc_step_r'] for k in range(-n, n + 1)]  # diameter change
    xs = [P['fc_rows_x'] + k * P['fc_pitch'] for k in range(-n, n + 1)]
    tools = []

    # ---- carriage row ----
    yc = P['fc_row_c_y']
    cc = [(x, yc) for x in xs]
    z_blend0 = T - P['fc_c_entry_depth'] - P['fc_c_blend']
    z_blend1 = T - P['fc_c_entry_depth']
    s_tri = root.sketches.add(plane_at(root, lo, planes)); s_tri.name = 'fc_C_triangle'
    s_bl0 = root.sketches.add(plane_at(root, z_blend0, planes)); s_bl0.name = 'fc_C_blend_start'
    s_bl1 = root.sketches.add(plane_at(root, z_blend1, planes)); s_bl1.name = 'fc_C_entry'
    for (x, y), d in zip(cc, offsets):
        o = d / 2
        rounded_triangle(s_tri, x, y, P['fc_c_inscribed'] / 2 + o, P['fc_c_fillet'] + o)
        rounded_triangle(s_bl0, x, y, P['fc_c_inscribed'] / 2 + o, P['fc_c_fillet'] + o)
        s_bl1.sketchCurves.sketchCircles.addByCenterRadius(adsk.core.Point3D.create(cm(x), cm(y), 0), cm((P['fc_c_entry_d'] + d) / 2))
    tools += extrude_each(root, s_tri, cc, z_blend0 - lo)
    tools += loft_each(root, s_bl0, s_bl1, cc)
    tools += extrude_each(root, s_bl1, cc, hi - z_blend1)

    # ---- toolplate row ----
    yt = P['fc_row_t_y']
    tc = [(x, yt) for x in xs]
    z_land0 = (T - P['fc_t_land']) / 2
    z_land1 = z_land0 + P['fc_t_land']
    z_tap0, z_tap1 = z_land0 - P['fc_t_taper'], z_land1 + P['fc_t_taper']
    s_ttri = root.sketches.add(plane_at(root, lo, planes)); s_ttri.name = 'fc_T_triangle'
    s_rb = root.sketches.add(plane_at(root, lo, planes)); s_rb.name = 'fc_T_round_bottom'
    s_tb0 = root.sketches.add(plane_at(root, z_tap0, planes)); s_tb0.name = 'fc_T_taper_bottom_start'
    s_tb1 = root.sketches.add(plane_at(root, z_land0, planes)); s_tb1.name = 'fc_T_taper_bottom_end'
    s_tt0 = root.sketches.add(plane_at(root, z_land1, planes)); s_tt0.name = 'fc_T_taper_top_start'
    s_tt1 = root.sketches.add(plane_at(root, z_tap1, planes)); s_tt1.name = 'fc_T_taper_top_end'
    for (x, y), d in zip(tc, offsets):
        o = d / 2
        r_in = P['fc_t_inscribed'] / 2 + o
        r_e = (P['fc_t_entry_d'] + d) / 2
        c = adsk.core.Point3D.create(cm(x), cm(y), 0)
        rounded_triangle(s_ttri, x, y, r_in, P['fc_t_fillet'] + o)
        s_rb.sketchCurves.sketchCircles.addByCenterRadius(c, cm(r_e))
        s_tb0.sketchCurves.sketchCircles.addByCenterRadius(c, cm(r_e))
        s_tb1.sketchCurves.sketchCircles.addByCenterRadius(c, cm(r_in))
        s_tt0.sketchCurves.sketchCircles.addByCenterRadius(c, cm(r_in))
        s_tt1.sketchCurves.sketchCircles.addByCenterRadius(c, cm(r_e))
    tools += extrude_each(root, s_ttri, tc, hi - lo)
    tools += extrude_each(root, s_rb, tc, z_tap0 - lo)
    tools += loft_each(root, s_tb0, s_tb1, tc)
    tools += loft_each(root, s_tt0, s_tt1, tc)
    tools += extrude_each(root, s_tt1, tc, hi - z_tap1)

    # cut all holes
    coll = adsk.core.ObjectCollection.create()
    for b in tools:
        coll.add(b)
    ci = root.features.combineFeatures.createInput(plate, coll)
    ci.operation = adsk.fusion.FeatureOperations.CutFeatureOperation
    ci.isKeepToolBodies = False
    root.features.combineFeatures.add(ci)

    # labels, engraved into the top face
    s_lab = root.sketches.add(plane_at(root, T, planes)); s_lab.name = 'fc_labels'
    texts = []
    def add_text(s, x, y, hgt):
        ti = s_lab.sketchTexts.createInput2(s, cm(hgt))
        half_w, half_h = hgt * 1.2 * max(len(s), 1) / 2 + 0.5, hgt / 2 + 0.5
        ti.setAsMultiLine(adsk.core.Point3D.create(cm(x - half_w), cm(y - half_h), 0),
                          adsk.core.Point3D.create(cm(x + half_w), cm(y + half_h), 0),
                          adsk.core.HorizontalAlignments.CenterHorizontalAlignment,
                          adsk.core.VerticalAlignments.MiddleVerticalAlignment, 0)
        texts.append(s_lab.sketchTexts.add(ti))
    for x, d in zip(xs, offsets):
        k = int(round(d / 2 * 100))  # per-side offset, hundredths of a mm
        lab = '0' if k == 0 else f'{k:+d}'
        add_text(lab, x, yc - P['fc_label_gap'], P['fc_label_h'])
        add_text(lab, x, yt - P['fc_label_gap'], P['fc_label_h'])
    mx = xs[0] - P['fc_pitch'] * 0.5 - P['fc_marker_h'] * 0.6
    add_text('C', mx, yc, P['fc_marker_h'])
    add_text('T', mx, yt, P['fc_marker_h'])
    for t in texts:
        ei = root.features.extrudeFeatures.createInput(t, adsk.fusion.FeatureOperations.CutFeatureOperation)
        ei.setDistanceExtent(False, adsk.core.ValueInput.createByReal(-cm(P['fc_engrave'])))
        ei.participantBodies = [plate]
        root.features.extrudeFeatures.add(ei)

    for i in range(root.sketches.count):
        root.sketches.item(i).isLightBulbOn = False
    app.activeViewport.fit()
    bb = plate.boundingBox
    print('bodies:', root.bRepBodies.count, '| faces:', plate.faces.count,
          '| volume cm3:', round(plate.volume, 3),
          '| bbox mm:', [round(v * 10, 3) for v in (bb.minPoint.x, bb.minPoint.y, bb.minPoint.z, bb.maxPoint.x, bb.maxPoint.y, bb.maxPoint.z)])
