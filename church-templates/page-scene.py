"""Turns a flat headline into a lit page: Bible paper, pressed ink and a woven marker ribbon in the seventh column.
Setup: pip install bpy.  Usage: python page-scene.py ink.jpg text.jpg out.png WIDTH HEIGHT SAMPLES"""
import bpy, sys, math, os
ink, text, out, W, H, smp = sys.argv[-6], sys.argv[-5], sys.argv[-4], int(sys.argv[-3]), int(sys.argv[-2]), int(sys.argv[-1])
U = 10.8; V = U * H / W                      # page size: 1 unit = 100 px of the design
bpy.ops.wm.read_factory_settings(use_empty=True); sc = bpy.context.scene
sc.render.engine = 'CYCLES'; sc.cycles.samples = smp; sc.cycles.use_denoising = True; sc.cycles.max_bounces = 4
sc.render.resolution_x, sc.render.resolution_y = W, H; sc.view_settings.view_transform = 'Standard'; sc.render.image_settings.file_format = 'PNG'
lin = lambda h: tuple((lambda x: x/12.92 if x <= .04045 else ((x+.055)/1.055)**2.4)(int(h[i:i+2], 16)/255) for i in (1, 3, 5)) + (1,)
w = bpy.data.worlds.new('w'); sc.world = w; w.use_nodes = True; bg = w.node_tree.nodes['Background']; bg.inputs[0].default_value = lin('#f0f0ee'); bg.inputs[1].default_value = .56
def nodes(name):
    m = bpy.data.materials.new(name); m.use_nodes = True; return m, m.node_tree.nodes, m.node_tree.links, m.node_tree.nodes['Principled BSDF']
def grid(nx, ny, fn, mat):
    v = [fn(i/nx, j/ny) for j in range(ny+1) for i in range(nx+1)]; f = [(j*(nx+1)+i, j*(nx+1)+i+1, (j+1)*(nx+1)+i+1, (j+1)*(nx+1)+i) for j in range(ny) for i in range(nx)]
    me = bpy.data.meshes.new('m'); me.from_pydata(v, [], f); me.materials.append(mat); uv = me.uv_layers.new()
    for l in me.loops: k = l.vertex_index; uv.data[l.index].uv = ((k % (nx+1))/nx, (k//(nx+1))/ny)
    for p in me.polygons: p.use_smooth = True
    o = bpy.data.objects.new('m', me); sc.collection.objects.link(o); return o
# paper with pressed ink
m, N, L, b = nodes('paper'); tc = N.new('ShaderNodeTexCoord')
def img(p): t = N.new('ShaderNodeTexImage'); t.image = bpy.data.images.load(os.path.abspath(p)); t.image.colorspace_settings.name = 'Non-Color'; t.extension = 'EXTEND'; L.new(tc.outputs['UV'], t.inputs[0]); return t.outputs[0]
def noise(scale, detail=6, coord='Object', stretch=None):
    n = N.new('ShaderNodeTexNoise'); n.inputs['Scale'].default_value = scale; n.inputs['Detail'].default_value = detail
    if stretch: mp = N.new('ShaderNodeMapping'); mp.inputs['Scale'].default_value = stretch; L.new(tc.outputs[coord], mp.inputs[0]); L.new(mp.outputs[0], n.inputs['Vector'])
    else: L.new(tc.outputs[coord], n.inputs['Vector'])
    return n.outputs[0]
def math_(op, a, b2):
    q = N.new('ShaderNodeMath'); q.operation = op
    for k, x in enumerate((a, b2)):
        if isinstance(x, (int, float)): q.inputs[k].default_value = x
        else: L.new(x, q.inputs[k])
    return q.outputs[0]
def mix(fac, a, b2):
    q = N.new('ShaderNodeMixRGB'); L.new(fac, q.inputs[0]) if not isinstance(fac, float) else setattr(q.inputs[0], 'default_value', fac)
    for k, x in ((1, a), (2, b2)): (L.new(x, q.inputs[k]) if not isinstance(x, tuple) else setattr(q.inputs[k], 'default_value', x))
    return q.outputs[0]
inkmask = math_('SUBTRACT', 1.0, img(ink)); txt = math_('SUBTRACT', 1.0, img(text))
fib = noise(3.2, 10, stretch=(1, 5, 1)); paper = mix(fib, lin('#ebe8e1'), lin('#f1eee8'))
page = mix(math_('MULTIPLY', txt, .0), paper, lin('#3a3028'))
mott = noise(26, 8); inkc = mix(mott, lin('#11406e'), lin('#194a79'))
L.new(mix(math_('MULTIPLY', inkmask, .985), page, inkc), b.inputs['Base Color']); b.inputs['Roughness'].default_value = .85
h = math_('ADD', math_('ADD', math_('MULTIPLY', noise(70, 8), .009), math_('MULTIPLY', noise(9, 5), .016)), math_('MULTIPLY', inkmask, -.034))
bp = N.new('ShaderNodeBump'); bp.inputs['Strength'].default_value = .55; bp.inputs['Distance'].default_value = 1.0; L.new(h, bp.inputs['Height']); L.new(bp.outputs[0], b.inputs['Normal'])
grid(60, 60, lambda u, v: (u*U, v*V, .05*math.sin(u*2.6+.4)*math.sin(v*2.1)), m)
# woven ribbon, lying loosely on the page and lifting in places
m, N, L, b = nodes('ribbon'); tc = N.new('ShaderNodeTexCoord')
RW, top, end = 1.22, V + .4, V * .165
length = top - end
def wave(scale, axis, prof='SIN'):
    n = N.new('ShaderNodeTexWave'); n.wave_type = 'BANDS'; n.bands_direction = axis; n.wave_profile = prof; n.inputs['Scale'].default_value = scale; mp = N.new('ShaderNodeMapping'); mp.inputs['Scale'].default_value = (RW, length, 1); L.new(tc.outputs['UV'], mp.inputs[0]); L.new(mp.outputs[0], n.inputs['Vector']); return n.outputs[1] if len(n.outputs) > 1 else n.outputs[0]
rib, warp = wave(9.0, 'Y'), wave(16.0, 'X')
sep = N.new('ShaderNodeSeparateXYZ'); L.new(tc.outputs['UV'], sep.inputs[0])
edge = math_('GREATER_THAN', math_('ABSOLUTE', math_('SUBTRACT', sep.outputs[0], .5), 0.0), .455)
base = mix(noise(2.2, 5, 'UV', (3, 14, 1)), lin('#eda31a'), lin('#ffc23c')); base = mix(math_('MULTIPLY', edge, .5), base, lin('#d98d10'))
L.new(base, b.inputs['Base Color']); b.inputs['Roughness'].default_value = .46
notch = math_('MULTIPLY', math_('SUBTRACT', 1.0, math_('MULTIPLY', math_('ABSOLUTE', math_('SUBTRACT', sep.outputs[0], .5), 0.0), 2.0)), .80)   # swallow-tail cut
cutv = math_('MULTIPLY', math_('SUBTRACT', math_('MULTIPLY', sep.outputs[1], length), notch), 70.0); cutn = N.new('ShaderNodeClamp'); L.new(cutv, cutn.inputs[0]); L.new(cutn.outputs[0], b.inputs['Alpha']); b.inputs['Sheen Weight'].default_value = .25
hh = math_('ADD', math_('ADD', math_('MULTIPLY', math_('MULTIPLY', rib, math_('ADD', .55, math_('MULTIPLY', noise(6, 4, 'UV', (2, 9, 1)), .9))), .010), math_('MULTIPLY', warp, .004)), math_('MULTIPLY', edge, .012))
bp = N.new('ShaderNodeBump'); bp.inputs['Strength'].default_value = .8; bp.inputs['Distance'].default_value = 1.0; L.new(hh, bp.inputs['Height']); L.new(bp.outputs[0], b.inputs['Normal'])
cx = 1080/7*6.5/100 - .01
def shape(u, t):                             # t = 0 at the cut end, 1 at the top of the page
    y = end + t*length; s = 1 - t
    sway = .045*math.sin(s*4.4 + .5); tw = .30*math.sin(s*4.6 + 2.6) + .10*math.sin(s*9.3 + 1.2)
    lift = .19 + .12*math.sin(s*4.6 + 1.1) + .035*math.sin(s*10.5) + (.16*(1 - t/.10)**2 if t < .10 else 0)
    x = (u - .5)*RW; cup = .055*math.cos((u - .5)*math.pi)*(1 + .8*math.sin(s*8.3))
    return (cx + sway + x*math.cos(tw), y - x*.05*math.sin(s*5), max(.07, lift + x*math.sin(tw) + cup + .012*math.sin(u*9 + s*31)))
r = grid(36, 520, shape, m); sol = r.modifiers.new('s', 'SOLIDIFY'); sol.thickness = .018; r.visible_diffuse = False
# raking window light from the upper right
def lamp(kind, e, col, rot, size):
    l = bpy.data.lights.new('l', kind); l.energy = e; l.color = lin(col)[:3]; l.angle = size; o = bpy.data.objects.new('l', l); sc.collection.objects.link(o); o.rotation_euler = rot
lamp('SUN', 2.86, '#fffaf1', (math.radians(-34), math.radians(38), 0), math.radians(15))
c = bpy.data.cameras.new('c'); c.type = 'ORTHO'; c.ortho_scale = V; o = bpy.data.objects.new('c', c); sc.collection.objects.link(o); o.location = (U/2, V/2, 20); sc.camera = o
sc.render.filepath = os.path.abspath(out); bpy.ops.render.render(write_still=True)
