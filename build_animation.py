"""Come and Go — music-synced 2D Grease Pencil v3 animated film.
Blender 4.3+; run: blender -b -t 4 --python build_animation.py -- --audio assets/come_and_go.mp3 --render
The story uses invented cartoon characters; it does not portray real performers.
"""
import bpy, math, os, sys, argparse, random
from mathutils import Vector

FPS=24
W,H=1280,720
PALETTE={
 'ink':(0.055,0.075,0.16,1),'white':(.96,.96,.94,1), 'cream':(.98,.88,.67,1),
 'gold':(.98,.72,.28,1),'oldsky':(.20,.29,.44,1),'newsky':(.08,.12,.30,1),
 'violet':(.39,.28,.65,1),'pink':(.97,.40,.56,1),'teal':(.23,.76,.75,1),
 'blue':(.31,.57,.94,1),'shadow':(.12,.17,.33,1),'brick':(.60,.31,.35,1),
 'green':(.24,.67,.46,1),'skin':(.68,.40,.29,1),'skin2':(.90,.62,.42,1),
 'skin3':(.44,.27,.23,1),'silver':(.62,.74,.80,1), 'red':(.98,.39,.36,1),
}

def argparser():
    pp=argparse.ArgumentParser()
    pp.add_argument('--audio',default='assets/come_and_go.mp3')
    pp.add_argument('--output',default='outputs/come_and_go.mp4')
    pp.add_argument('--preview', action='store_true')
    pp.add_argument('--render', action='store_true')
    pp.add_argument('--blend',default='outputs/come_and_go.blend')
    return pp.parse_args(sys.argv[sys.argv.index('--')+1:] if '--' in sys.argv else [])

# Frames are aligned approximately to the user-supplied song's progression.
# Adjust the times in timeline.csv / this SCENES table for a revised edit.
SCENES=[
  (0, 25, 'THE RETURN', 'A voice from yesterday'),
  (25, 52, 'MEMORIES', 'The avenue we once knew'),
  (52, 82, 'NEW STREETS', 'Glass towers replace our corner store'),
  (82, 112, 'HUMAN HEART', 'We built our world with handshakes and time'),
  (112, 145, 'COME AND GO', 'Generations roll, but love stays true'),
  (145, 180, 'SCREENS', 'Friends became profiles; the distance grew'),
  (180, 212, 'COMPASSION', 'Can progress still make room for us?'),
  (212, 241, 'NEW CONNECTIONS', 'A hand reaches through the screen'),
  (241, 266, 'THE CHORUS', 'The future can have a heart'),
  (266, 287, 'HOME', 'The song goes on'),
]

# Camera looks down -Z, with the Grease Pencil drawing XY plane facing it.
def mat(name,color,fill=True):
    m=bpy.data.materials.get('INK_'+name) or bpy.data.materials.new('INK_'+name)
    bpy.data.materials.create_gpencil_data(m)
    m.grease_pencil.color=color
    m.grease_pencil.show_fill=fill
    m.grease_pencil.fill_color=color
    return m

def geometry_circle(cx,cy,r,n=30):
    return [(cx+math.cos(2*math.pi*i/n)*r,cy+math.sin(2*math.pi*i/n)*r) for i in range(n)]

def poly(*coords):return list(coords)

def rect(x,y,w,h):return [(x,y),(x+w,y),(x+w,y+h),(x,y+h)]

def arc(cx,cy,rx,ry,start=0,end=math.pi,n=20):
    return [(cx+math.cos(start+(end-start)*i/(n-1))*rx,cy+math.sin(start+(end-start)*i/(n-1))*ry) for i in range(n)]

class Draw:
    def __init__(self,scene_index,start_frame,end_frame):
        self.index=scene_index;self.start_frame=start_frame;self.end_frame=end_frame
        data=bpy.data.grease_pencils_v3.new(f'Shot {scene_index+1:02d} · Ink') if hasattr(bpy.data,'grease_pencils_v3') else bpy.data.grease_pencils.new(f'Shot {scene_index+1:02d} · Ink')
        self.obj=bpy.data.objects.new(f'SHOT_{scene_index+1:02d}_GREASE_PENCIL',data)
        bpy.context.collection.objects.link(self.obj)
        # A single GP object per shot, independently editable in Blender.
        self.layer=data.layers.new('Illustration',set_active=True)
        self.frame=self.layer.frames.new(start_frame)
        self.draw=self.frame.drawing
        self.mats={}
        self.stroke_count=0
    def ink(self,pts,color,fill=True,thickness=.018):
        if not pts:return
        if color not in self.mats:
            self.mats[color]=len(self.obj.data.materials)
            self.obj.data.materials.append(mat(color,PALETTE[color],fill))
        self.draw.add_strokes([len(pts)])
        stroke=self.draw.strokes[-1]
        stroke.material_index=self.mats[color]
        stroke.cyclic=fill
        # Points live in the same plane; stroke order controls the hand-drawn layering.
        for p,(x,y) in zip(stroke.points,pts):
            p.position=(float(x),float(y),0.0)
            p.radius=thickness
            p.opacity=1.0
        self.stroke_count+=1
    def box(self,x,y,w,h,color):self.ink(rect(x,y,w,h),color)
    def line(self,pts,color='white',width=.025):self.ink(pts,color,False,width)
    def disk(self,x,y,r,color):self.ink(geometry_circle(x,y,r),color)
    def person(self,x,y,s=1,kind=0,raising=False):
        face=['skin','skin2','skin3'][kind%3]
        coat=['gold','pink','teal','blue'][kind%4]
        self.box(x-.24*s,y-.95*s,.48*s,.92*s,coat)
        self.disk(x,y+.30*s,.27*s,face)
        self.ink(arc(x,y+.34*s,.29*s,.25*s,0,math.pi), 'ink')
        self.disk(x-.09*s,y+.32*s,.026*s,'ink');self.disk(x+.09*s,y+.32*s,.026*s,'ink')
        self.line([(x-.08*s,y+.17*s),(x+.08*s,y+.17*s)],'ink',.012)
        self.line([(x-.13*s,y-.97*s),(x-.14*s,y-1.30*s)],'ink',.045)
        self.line([(x+.13*s,y-.97*s),(x+.14*s,y-1.30*s)],'ink',.045)
        if raising:
            self.line([(x+.22*s,y-.28*s),(x+.49*s,y+.01*s),(x+.65*s,y+.43*s)],face,.052)
            self.disk(x+.65*s,y+.46*s,.085*s,face)
        else:
            self.line([(x+.2*s,y-.25*s),(x+.39*s,y-.69*s)],face,.052)
        self.line([(x-.2*s,y-.25*s),(x-.35*s,y-.67*s)],face,.052)
    def skyline(self,modern=False):
        self.box(-9,-5,18,10, 'newsky' if modern else 'oldsky')
        self.disk(4.7,2.65,.64,'pink' if modern else 'gold')
        seed=random.Random(600+(1 if modern else 0))
        for i in range(15):
            x=-9+i*1.25
            h=seed.uniform(1.65,5.8 if modern else 3.4)
            self.box(x,-3.0,1.05,h,'violet' if modern and i%3==0 else 'shadow')
            for yy in range(int(h*1.5)):
                if seed.random()>.45:self.box(x+.18, -2.7+yy*.57,.14,.20,'teal' if modern else 'cream')
        self.box(-9,-3.05,18,.20,'ink')
        self.line([(-9,-3.7),(9,-3.7)],'silver',.027)
    def clouds(self):
        for x,y in [(-5,2.5),(2.5,2.8)]:
            self.line(arc(x,y,1.0,.24,0,math.pi,22),'silver',.045)
    def starburst(self,x,y,col='teal'):
        for i in range(8):
            a=i*math.pi/4
            self.line([(x+math.cos(a)*.14,y+math.sin(a)*.14),(x+math.cos(a)*.33,y+math.sin(a)*.33)],col,.023)
    def phone(self,x,y,w=.65,h=1.2):
        self.box(x,y,w,h,'ink');self.box(x+.07,y+.12,w-.14,h-.25,'blue')
        self.disk(x+w*.5,y+.11,.035,'cream')
        self.line([(x+.16,y+h*.65),(x+w-.15,y+h*.65)],'white',.025)
    def tree(self,x,y,size=1):
        self.box(x-.09*size,y-.55*size,.18*size,.88*size,'brick')
        self.disk(x,y+.40*size,.58*size,'green')
        self.disk(x-.36*size,y+.23*size,.36*size,'green')
        self.disk(x+.35*size,y+.25*size,.34*size,'green')
    def ground(self):
        self.box(-9,-5,18,1.83,'shadow')
        self.line([(-9,-3.17),(9,-3.17)],'cream',.025)


def set_caption(text,sec_start,sec_end,scene_idx):
    # Text overlay uses Blender's 2D font object. All drawn illustrations remain Grease Pencil.
    curve=bpy.data.curves.new(f'Caption_{scene_idx}','FONT');curve.body=text
    curve.align_x='CENTER';curve.align_y='CENTER';curve.size=.46;curve.extrude=0
    obj=bpy.data.objects.new(f'CAPTION_{scene_idx:02d}',curve)
    bpy.context.collection.objects.link(obj);obj.location=(0,-3.68,.2)
    curve.materials.append(create_text_mat())
    visibility(obj,int(sec_start*FPS)+1,int(sec_end*FPS))
    return obj

_text_mat=None
def create_text_mat():
    global _text_mat
    if _text_mat is None:
        m=bpy.data.materials.new('Caption warm white');m.diffuse_color=PALETTE['white'];_text_mat=m
    return _text_mat

def visibility(obj,a,b):
    for f,hidden in [(1,True),(a,False),(b,False),(b+1,True)]:
        obj.hide_render=hidden;obj.keyframe_insert(data_path='hide_render',frame=f)
        obj.hide_viewport=hidden;obj.keyframe_insert(data_path='hide_viewport',frame=f)
    for action in [getattr(obj.animation_data,'action',None)]:
        if action and hasattr(action,'fcurves'):
            for fc in action.fcurves:
                for kp in fc.keyframe_points:kp.interpolation='CONSTANT'

def main():
    args=argparser()
    bpy.ops.object.select_all(action='SELECT');bpy.ops.object.delete(use_global=False)
    scene=bpy.context.scene
    scene.render.engine='BLENDER_EEVEE_NEXT' if 'BLENDER_EEVEE_NEXT' in [e.identifier for e in bpy.types.RenderSettings.bl_rna.properties['engine'].enum_items] else 'BLENDER_EEVEE'
    scene.render.resolution_x=W;scene.render.resolution_y=H;scene.render.resolution_percentage=100
    scene.render.fps=FPS;scene.render.image_settings.file_format='PNG'
    scene.render.film_transparent=False
    scene.world.color=(.05,.06,.12)
    scene.view_settings.view_transform='Standard'
    bpy.ops.object.camera_add(location=(0,0,20))
    camera=bpy.context.object;camera.name='CAMERA · 2D';camera.data.type='ORTHO';camera.data.ortho_scale=10
    scene.camera=camera
    # Assumes 1280x720 / 16:9: visible x coordinate ±8.89, y ±5.
    for idx,(start,end,title,caption) in enumerate(SCENES):
        first=int(start*FPS)+1;last=min(int(end*FPS),int(287*FPS))
        d=Draw(idx,first,last)
        if idx==0:
            d.skyline();d.clouds();d.ground()
            d.line(arc(0,0,1.7,1.7,0,2*math.pi,65),'gold',.09)
            d.disk(0,0,.95,'ink');d.person(0,-.03,1.00,0)
            for a in range(8):d.starburst(-6+a*1.7,2.8 if a%2 else 1.9,'gold')
        elif idx==1:
            d.skyline();d.ground();d.tree(-6,-2.7,1.25);d.tree(5.5,-2.55,.85)
            d.box(-3.6,-2.9,3.2,2.8,'brick');d.box(-3.25,-1.8,2.5,.88,'cream')
            d.person(1.2,-1.8,1.35,1,True);d.person(3.2,-2.0,1.1,0)
        elif idx==2:
            d.skyline(True);d.ground();d.box(-3.1,-2.9,3.2,5,'silver')
            for i in range(4):
                for j in range(5):d.box(-2.9+i*.72,-2.55+j*.8,.44,.52,'blue')
            d.person(2.5,-2,1.4,0)
        elif idx==3:
            d.box(-9,-5,18,10,'violet');d.disk(-4,1.1,2.3,'pink');d.disk(4,1.1,2.3,'blue')
            d.person(-3.2,-.2,1.8,1,True);d.person(3.2,-.2,1.8,2,True)
            d.line([(-1.7,-.1),(-.7,.25),(0,.6),(.7,.25),(1.7,-.1)],'cream',.10)
            d.starburst(0,.65,'gold')
        elif idx==4:
            d.skyline(True);d.ground()
            for x,k in [(-5,1),(-2,2),(1,0),(4,1)]:d.person(x,-1.9,1.15,k,True)
            for x in [-6,-3,0,3,6]:d.starburst(x,2.65,'gold')
        elif idx==5:
            d.box(-9,-5,18,10,'newsky')
            for i in range(9):
                x=-7+i*1.75;y=1.35 if i%2==0 else -1.0
                d.phone(x,y,.75,1.45)
                d.line([(x+.37,y+.65),(x+.7,y+.95)],'teal',.02)
            d.person(0,-1.7,.94,2)
            d.line([(-8,-2.8),(8,-2.8)],'violet',.05)
        elif idx==6:
            d.skyline(True);d.ground();d.person(-4,-1.75,1.45,0,True)
            d.person(4,-1.75,1.45,1,True)
            d.ink([(-.1,.2),(-1.5,1.2),(-2.2,.5),(-.5,-1.2),(.0,-1.6),(.5,-1.2),(2.2,.5),(1.5,1.2)],'red')
            d.disk(0,.1,.36,'pink')
        elif idx==7:
            d.box(-9,-5,18,10,'oldsky');d.ground();d.disk(-3.5,.9,2.5,'blue');d.disk(3.5,.9,2.5,'teal')
            d.person(-4,-1.7,1.20,1,True);d.person(4,-1.7,1.20,2,True)
            for x in [-2,-1,0,1,2]:d.starburst(x,1,'gold')
        elif idx==8:
            d.skyline(True);d.ground()
            for x,k in [(-6,0),(-3.5,1),(-1,2),(1.5,0),(4,1),(6,2)]:d.person(x,-1.9,1,k,True)
            for x in range(-7,8,2):d.starburst(x,3,'teal')
        else:
            d.box(-9,-5,18,10,'oldsky');d.disk(0,.9,2.3,'gold')
            d.tree(-5,-2.1,1.7);d.tree(5,-2.1,1.7)
            d.person(-1.6,-1.9,1.2,1,True);d.person(1.6,-1.9,1.2,2,True)
            d.line([(-1,-.75),(0,-.2),(1,-.75)],'white',.075)
        visibility(d.obj,first,last)
        # Gentle hand-drawn-style motion throughout each shot: drifting ink, sway and pulse.
        # Keyframing the Grease Pencil object rather than replacing drawings keeps it editable.
        motion=[(first,0.0,0.0,1.0),(int(first+(last-first)*.28),-.10,.07,1.02),
                (int(first+(last-first)*.62),.11,-.05,1.035),(last,0.0,.03,1.015)]
        for f,xoff,yoff,z in motion:
            d.obj.location=(xoff,yoff,0)
            d.obj.scale=(z,z,z)
            d.obj.keyframe_insert(data_path='location',frame=f)
            d.obj.keyframe_insert(data_path='scale',frame=f)
        set_caption(caption,start,end-0.05,idx)
        print(f'Shot {idx+1:02d}: {title}; {d.stroke_count} Grease Pencil strokes',flush=True)

    scene.frame_start=1;scene.frame_end=int(286.992*FPS)
    scene.frame_set(1)
    scene.render.image_settings.color_mode='RGBA'
    # Sequencer audio is synced by Blender to the provided asset (audio not committed to GitHub).
    audio=os.path.abspath(args.audio)
    if os.path.isfile(audio):
        try:
            seq=scene.sequence_editor_create()
            strip=seq.strips.new_sound('Come and Go · original audio',audio,channel=1,frame_start=1)
            strip.volume=1.0
        except Exception as ex:
            print('Cannot attach audio in sequencer:',ex)
    else:print('Audio absent, render will be silent:',audio)
    blend_path=os.path.abspath(args.blend)
    os.makedirs(os.path.dirname(blend_path),exist_ok=True)
    bpy.ops.wm.save_as_mainfile(filepath=blend_path)
    print('Saved editable Blender scene:',blend_path,flush=True)
    if args.render:
        out=os.path.abspath(args.output)
        os.makedirs(os.path.dirname(out),exist_ok=True)
        scene.render.image_settings.color_mode='RGB'
        scene.render.image_settings.file_format='FFMPEG'
        scene.render.ffmpeg.format='MPEG4';scene.render.ffmpeg.codec='H264'
        scene.render.ffmpeg.audio_codec='AAC';scene.render.ffmpeg.audio_bitrate=192
        scene.render.filepath=out
        if args.preview:
            scene.render.resolution_percentage=40
            scene.render.fps=12
            scene.frame_end=min(12*28,scene.frame_end)
        bpy.ops.render.render(animation=True)
        print('Rendered:',out,flush=True)

if __name__=='__main__':main()
