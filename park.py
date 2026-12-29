"""Original miniature park transformation, rendered with Blender's Python API."""
import bpy, math, os, random, sys
from mathutils import Vector
random.seed(21)
bpy.ops.object.select_all(action='SELECT'); bpy.ops.object.delete(use_global=False)
scene=bpy.context.scene
scene.render.engine='BLENDER_WORKBENCH'
scene.display.shading.light='STUDIO'
scene.display.render_aa='8'
scene.display.shading.studio_light='paint.sl'
scene.display.shading.color_type='MATERIAL'
scene.display.shading.show_shadows=True
scene.display.shading.show_cavity=True
scene.display.shading.cavity_type='BOTH'
scene.display.shading.curvature_ridge_factor=1.3
scene.display.shading.curvature_valley_factor=1.0
scene.display.shading.show_specular_highlight=True
scene.display.shading.background_type='WORLD'
scene.world.color=(0.105,0.155,0.20)
scene.render.resolution_x=540; scene.render.resolution_y=960
scene.render.resolution_percentage=100
scene.render.fps=12; scene.frame_start=1; scene.frame_end=192
scene.render.image_settings.file_format='PNG'
scene.view_settings.view_transform='Standard'
scene.render.film_transparent=False
out=os.environ.get('VIDEO_FRAMES','out/frames')
os.makedirs(out,exist_ok=True)
scene.render.filepath=os.path.abspath(out)+'/frame'
def mat(name,hex):
    m=bpy.data.materials.new(name); m.diffuse_color=tuple(int(hex[i:i+2],16)/255 for i in (0,2,4))+(1,); return m
M={k:mat(k,v) for k,v in dict(
    soil='856A54',edge='B99C76',mud='674638',water='557E85',turf='64A65A',grass='3C753D',
    sand='D9BE90',concrete='C9BFB0',road='4B5360',line='E9E2C7',wall='C1AF93',roof='97534A',
    trunk='654936',leaves='547A3D',leaf2='80A34D',rust='964B34',red='BC443B',
    blue='427C9D',yellow='F4BC34',black='303941',white='ECE7D9',steel='7C8993',
    wood='98683E',orange='F58239',skin='A86C43',deep='2E4C52',trash='6D777D',
    flower='C67588',rubber='426E87',light='FFD890').items()}
def material(obj,key):
    obj.data.materials.append(M[key]); return obj
def cube(name,loc,scale,key,parent=None,rot=(0,0,0),bev=.04):
    bpy.ops.mesh.primitive_cube_add(size=1,location=loc,rotation=rot)
    o=bpy.context.object;o.name=name;o.dimensions=scale;bpy.ops.object.transform_apply(location=False,rotation=False,scale=True)
    if bev:
        b=o.modifiers.new('soft edges','BEVEL');b.width=bev;b.segments=2
        o.modifiers.new('normal','WEIGHTED_NORMAL')
    material(o,key)
    if parent:o.parent=parent
    return o
def ball(name,loc,sz,key,parent=None):
    bpy.ops.mesh.primitive_ico_sphere_add(subdivisions=2,radius=1,location=loc)
    o=bpy.context.object;o.name=name;o.scale=sz;material(o,key)
    if parent:o.parent=parent
    return o
def cylinder(name,loc,r,depth,key,parent=None,rot=(0,0,0),vertices=16):
    bpy.ops.mesh.primitive_cylinder_add(vertices=vertices,radius=r,depth=depth,location=loc,rotation=rot)
    o=bpy.context.object;o.name=name;material(o,key)
    if parent:o.parent=parent
    return o
def beam(name,a,b,r,key,parent=None):
    a,b=Vector(a),Vector(b);d=b-a
    o=cylinder(name,(a+b)/2,r,d.length,key,parent)
    o.rotation_euler=d.to_track_quat('Z','Y').to_euler();return o
def group(name,loc=(0,0,0)):
    o=bpy.data.objects.new(name,None);scene.collection.objects.link(o);o.location=loc;return o
def key(o,prop,frame,value):
    setattr(o,prop,value);o.keyframe_insert(data_path=prop,frame=frame)
def f(s): return 1+int(s*12)
def reveal(o,start,end):
    key(o,'scale',f(start),(.001,.001,.001));key(o,'scale',f(end),(1,1,1))
def remove(o,start,end):
    key(o,'scale',f(start),(1,1,1));key(o,'scale',f(end),(.001,.001,.001))
def move(o,t,loc):key(o,'location',f(t),loc)
def route(o,points):
    for t,x,y,z in points:move(o,t,(x,y,z))
# fixed diorama: same wall, three trees, street and buildings throughout the clip
cube('base',(0,0,-.39),(11,10.2,.73),'edge',bev=.14)
cube('abandoned lot',(0,0,-.025),(8.8,9.6,.12),'soil',bev=.025)
cube('street',(4.94,0,.015),(1.1,10,.12),'road',bev=.02)
cube('sidewalk',(4.13,0,.065),(.48,10,.11),'concrete',bev=.02)
for y in [-4,-2,0,2,4]:cube('road marking',(4.96,y,.083),(.045,.8,.01),'line',bev=0)
cube('rear wall',(0,4.65,.62),(8.75,.21,1.22),'wall')
cube('left wall',(-4.35,.2,.46),(.2,8.8,.95),'wall')
for x in [-4.1,-2.1,0,2.1,4.1]:cube('wall cap',(x,4.65,1.25),(.32,.35,.18),'concrete')
# small houses on fixed far left
for x,y,h in [(-3.45,3.15,1.23),(-3.45,1.1,1.1)]:
    cube('house',(x,y,h/2),(1.4,1.65,h),'wall')
    cube('roof',(x,y,h+.13),(1.57,1.78,.30),'roof')
    cube('door',(x+.70,y-.2,.42),(.025,.41,.78),'wood')
    cube('window',(x+.71,y+.38,.76),(.03,.42,.38),'blue')
# trees
for x,y in [(-1.6,3.55),(.6,3.70),(2.6,3.45)]:
    cylinder('tree trunk',(x,y,.84),.12,1.6,'trunk')
    for dx,dy,z,s,c in [(-.2,0,1.73,.60,'leaves'),(.25,.12,1.97,.62,'leaf2'),(0,-.18,2.2,.53,'leaves')]:
        ball('tree canopy',(x+dx,y+dy,z),(s,s,.86*s),c)
# irregular flooded puddle and litter
puddle=group('flood water')
for i in range(16):
    x=random.uniform(-2.2,2.4);y=random.uniform(-3.3,2.4)
    ball('connected muddy water',(x,y,.075),(random.uniform(.7,1.55),random.uniform(.5,1.1),.055),'water',puddle)
remove(puddle,1.4,5.6)
# pump and hose as the water drains
pump=group('water pump',(-2.55,-3.65,.10))
cube('pump engine',(0,0,.29),(.52,.39,.44),'yellow',pump)
cylinder('pump outlet',(.25,0,.22),.10,.18,'steel',pump,rot=(0,math.pi/2,0))
beam('hose',(.25,0,.14),(1.2,.45,.10),.055,'black',pump)
beam('hose',(1.2,.45,.10),(2.1,1.1,.09),.055,'black',pump)
reveal(pump,.7,1.4);remove(pump,5.5,6.1)
junk=[]
for i in range(22):
    x=random.uniform(-2.5,3.0);y=random.uniform(-3.9,2.7)
    g=group('debris %02d'%i,(x,y,.12));junk.append(g)
    if i%4==0:
        cube('scrap timber',(0,0,.04),(.62,.11,.10),'wood',g,rot=(0,0,i*.71))
    elif i%4==1:
        cylinder('tire',(0,0,.045),.13,.08,'black',g)
        cylinder('rim',(0,0,.095),.067,.02,'mud',g)
    else:cube('rubble',(0,0,.03),(.19,.16,.13),'trash' if i%2 else 'rust',g,rot=(.14,.31,i))
# old slide to become a new playground
old=group('rusty red slide',(2.65,1.0,.09))
beam('old ladder rail',(-.45,-.25,0),(-.34,-.03,.85),.05,'rust',old)
beam('old ladder rail',(-.45,.25,0),(-.34,.18,.85),.05,'rust',old)
cube('old slide plank',(.09,0,.50),(1.16,.46,.09),'rust',old,rot=(0,.65,0))
remove(old,3.3,4.4)
# miniature workers; constant silhouettes, bright safety equipment
def worker(name,x,y,z=0.14):
    root=group(name,(x,y,z))
    for dx in [-.115,.115]:
        cylinder('trouser',(dx,0,.20),.075,.35,'deep',root)
        cube('boot',(dx,-.055,.055),(.15,.22,.12),'black',root,bev=.02)
    cube('reflective vest',(0,0,.52),(.39,.26,.34),'orange',root,bev=.07)
    cube('vest stripe',(0,-.136,.50),(.35,.015,.04),'yellow',root,bev=0)
    ball('head',(0,0,.80),(.145,.14,.16),'skin',root)
    ball('hardhat',(0,0,.86),(.175,.17,.085),'yellow',root)
    beam('arm left',(-.21,0,.64),(-.29,-.13,.40),.065,'orange',root)
    beam('arm right',(.21,0,.64),(.30,-.09,.40),.065,'orange',root)
    return root
w1=worker('worker with brush',-2.7,-3.1);w2=worker('worker with shovel',3.0,-2.8);w3=worker('landscape worker',-1.9,1.9)
beam('brush',(.30,-.1,.41),(.46,-.6,.03),.028,'wood',w1)
cube('brush head',(.46,-.60,.03),(.30,.13,.09),'black',w1)
beam('shovel',(.30,-.1,.41),(.50,-.53,.04),.028,'wood',w2)
cube('shovel head',(.52,-.57,.03),(.20,.25,.06),'steel',w2)
route(w1,[(0,-2.7,-3.1,.14),(2,-.3,-2.9,.14),(4,1.5,-1.7,.14),(6,-2.3,-1.5,.14),(8,-1.9,-3.4,.14),(11,-2.9,-2,.15),(14,-2.2,-3.8,.15),(16,-2.2,-3.8,.15)])
route(w2,[(0,3,-2.8,.14),(2,2.3,-.7,.14),(4,2.8,1.7,.14),(6,3.2,-3.5,.14),(9,1.2,-2.9,.15),(12,2.1,1.8,.15),(14,3.5,-2,.15),(16,3.5,-2,.15)])
route(w3,[(0,-1.9,1.9,.14),(3,-.4,2.8,.14),(5,2.2,2.6,.14),(7,2.9,-.1,.14),(10,-.3,1.0,.15),(12,-1.1,-.7,.15),(14,-1.08,-3,.15),(16,-1.08,-3,.15)])
for i,g in enumerate(junk):
    t=1.05+(i/22)*4.25
    base=tuple(g.location)
    move(g,t,base);move(g,t+.50,(3.3,-3.4,.44));remove(g,t+.42,t+.64)
# real moving service cart to collect the old debris
cart=group('maintenance cart',(3.35,-3.65,.10))
cube('cart deck',(0,0,.32),(1.04,.67,.19),'yellow',cart)
cube('cart bin',(-.20,0,.58),(.59,.62,.37),'steel',cart)
cube('cart bonnet',(.35,0,.49),(.29,.63,.30),'yellow',cart)
for x in [-.37,.38]:
    for y in [-.39,.39]:cylinder('wheel',(x,y,.18),.19,.15,'black',cart,rot=(math.pi/2,0,0))
route(cart,[(0,3.45,-3.8,.10),(1.0,3.45,-3.8,.10),(2.9,1.6,-3.1,.10),(3.7,2.7,-2.2,.10),(5.7,3.65,-3.8,.10),(6.7,5,-4.7,.10)])
remove(cart,6.7,7.1)
# paths and lawn install in staggered sections, not an instantaneous swap.
for idx,(x,y,dx,dy) in enumerate([(-.2,-3.73,6.7,.70),(-.2,-2.3,.75,2.1),(-.2,-.3,.75,2.1),(-.2,1.65,.75,1.8),(1.45,-.4,2.65,.72),(-1.6,-.4,2.25,.72)]):
    g=group('paving section',(x,y,.09))
    cube('laid sand slab',(0,0,.02),(dx,dy,.10),'sand',g,bev=.014)
    reveal(g,5.8+idx*.32,6.65+idx*.32)
# tile sections of lawn. Keep the cross axis clear. 
idx=0
for x in [-2.9,-1.62,1.20,2.56]:
    for y in [-2.6,-1.43,.53,1.63,2.66]:
        if x<-2.5 and y>0:continue
        if x>0 and y>0:continue # rubber play zone
        g=group('turf roll',(x,y,.085))
        cube('installed grass',(0,0,.035),(1.24,1.10,.14),'turf',g,bev=.035)
        t=6.8+idx*.17;reveal(g,t,t+.56);idx+=1
# sports/play safety surface
play=group('rubber safety flooring',(1.85,1.46,.12))
cube('blue rubber mat',(0,0,0),(3.0,3.0,.15),'rubber',play,bev=.045)
for i in range(5):
    for j in range(5):
        if (i+j)%3==0:ball('color dot',(-1.1+i*.55,-1.1+j*.55,.086),(.12,.12,.021),'yellow',play)
reveal(play,9.0,9.85)
slide=group('new playground slide',(1.05,1.45,.22))
for x in [-.40,.40]:
    beam('red slide ladder rail',(x,-.50,.05),(x,.02,1.29),.065,'yellow',slide)
    beam('tower upright',(x,.08,.05),(x,.08,1.29),.055,'blue',slide)
for z in [.24,.46,.68,.90,1.13]:beam('ladder rung',(-.40,-.5+z*.35,z),(.40,-.5+z*.35,z),.032,'steel',slide)
cube('slide platform',(0,.09,1.25),(.88,.58,.14),'blue',slide)
cube('slide chute',(0,.76,.74),(.61,1.66,.10),'red',slide,rot=(.68,0,0))
for x in [-.32,.32]:beam('slide edge',(x,.21,1.26),(x,1.35,.22),.052,'red',slide)
reveal(slide,10.0,11.25)
swing=group('new swing',(2.74,1.42,.22))
for side in [-.46,.46]:
    beam('swing upright',(side,-.56,0),(side,0,1.47),.055,'yellow',swing)
    beam('swing upright',(side,.56,0),(side,0,1.47),.055,'yellow',swing)
beam('top beam',(-.58,0,1.48),(.58,0,1.48),.07,'red',swing)
for x in [-.23,.23]:
    beam('chain',(x,0,1.42),(x,0,.54),.02,'steel',swing)
cube('seat',(0,0,.5),(.60,.33,.09),'blue',swing)
reveal(swing,11.15,12.30)
# benches & flowers and lamps
for i,(x,y) in enumerate([(-1.6,-2.35),(1.7,-2.35),(-1.58,1.0)]):
    g=group('park bench',(x,y,.16))
    for dx in [-.45,.45]:
        cube('bench leg',(dx,0,.21),(.10,.38,.40),'steel',g)
    for j in [-.13,0,.13]:cube('bench slat',(0,j,.42),(1.03,.105,.075),'wood',g,bev=.016)
    for z in [.64,.80]:cube('bench back',(0,.17,z),(1.03,.075,.12),'wood',g,bev=.016)
    reveal(g,11.25+i*.28,12.0+i*.28)
for i,(x,y) in enumerate([(-3.65,-2.1),(-3.65,-.75),(3.64,-2.2),(3.64,-.7),(3.6,2.98)]):
    g=group('flowers',(x,y,.15))
    cube('planter',(0,0,.12),(.54,.55,.22),'wood',g)
    for a in range(6):
        angle=a*math.tau/6
        ball('leaf',(.15*math.cos(angle),.15*math.sin(angle),.25),(.12,.10,.10),'grass',g)
        ball('flower',(.15*math.cos(angle),.15*math.sin(angle),.34),(.075,.075,.055),'flower' if a%2 else 'yellow',g)
    reveal(g,11.8+i*.18,12.7+i*.18)
# slightly push in on finished park, stable viewpoint and same scene
bpy.ops.object.camera_add(location=(10,-15.2,13.6))
cam=bpy.context.object;cam.name='fixed portrait camera'
target=Vector((0,0,.5));cam.rotation_euler=(target-cam.location).to_track_quat('-Z','Y').to_euler();cam.data.type='ORTHO';cam.data.ortho_scale=24.0;scene.camera=cam
# choose consistent projection rather than perspective jump.
for o in scene.objects:
    if o.animation_data and o.animation_data.action:
        for curve in o.animation_data.action.fcurves:
            for k in curve.keyframe_points:k.interpolation='BEZIER'
# still mode for fast QA before final rendering
if os.environ.get('VIDEO_STILLS')=='1':
    for frame in (1,48,96,144,192):
        scene.frame_set(frame)
        scene.render.filepath=os.path.abspath(out)+f'/qa-{frame:03d}.png'
        bpy.ops.render.render(write_still=True)
else:bpy.ops.render.render(animation=True)
