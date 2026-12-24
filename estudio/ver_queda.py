"""Pose final da death com chão e sombra, vista a 8, 25 e 52 graus.
Uso (da raiz): python3 estudio/ver_queda.py <saida.png> <slug> [<slug>...]"""
import bpy,sys,math,os
from mathutils import Vector
from PIL import Image,ImageDraw
out=sys.argv[1];rows=[]
for s in sys.argv[2:]:
  bpy.ops.wm.read_factory_settings(use_empty=True)
  bpy.ops.import_scene.gltf(filepath=f'personagens/{s}/{s}.glb')
  arm=[o for o in bpy.data.objects if o.type=='ARMATURE'][0]
  for t in arm.animation_data.nla_tracks:t.mute=True
  sc=bpy.context.scene;sc.render.engine='CYCLES';sc.cycles.samples=12;sc.cycles.use_denoising=False;sc.render.threads_mode='FIXED';sc.render.threads=2
  sc.render.resolution_x=640;sc.render.resolution_y=360
  w=bpy.data.worlds.new('w');w.use_nodes=True;w.node_tree.nodes['Background'].inputs[0].default_value=(.45,.48,.55,1);sc.world=w
  l=bpy.data.objects.new('l',bpy.data.lights.new('l','SUN'));l.data.energy=3;l.rotation_euler=(.5,.3,.4);sc.collection.objects.link(l)
  bpy.ops.mesh.primitive_plane_add(size=12)
  c=bpy.data.objects.new('c',bpy.data.cameras.new('c'));c.data.lens=50;sc.collection.objects.link(c);sc.camera=c
  a=[x for x in bpy.data.actions if x.name.startswith('death')][0];arm.animation_data.action=a
  try:arm.animation_data.action_slot=a.slots[0]
  except Exception:pass
  sc.frame_set(int(a.frame_range[1]));P=lambda b:arm.matrix_world@arm.pose.bones['mixamorig:'+b].head
  h,n=P('Hips'),P('Head');t=(h+n)/2;ax=(n-h);base=math.degrees(math.atan2(ax.y,ax.x));R=[]
  for az,el in((base+90,8),(base-90,8),(base-90,25),(base-90,52)):
    A,B=math.radians(az),math.radians(el);d=Vector((math.cos(A)*math.cos(B),math.sin(A)*math.cos(B),math.sin(B)))
    c.location=t+d*3;c.rotation_euler=(-d).to_track_quat('-Z','Y').to_euler();p=f'{out}.{os.getpid()}.png';sc.render.filepath=p
    bpy.ops.render.render(write_still=True);im=Image.open(p).convert('RGB');ImageDraw.Draw(im).text((8,8),f'{s} {el}',fill=(120,0,0));R.append(im);os.remove(p)
  rows.append(R)
o=Image.new('RGB',(2560,360*len(rows)))
for i,R in enumerate(rows):
  for j,m in enumerate(R):o.paste(m,(640*j,360*i))
o.save(out)
