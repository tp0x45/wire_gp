"""Optional developer preview using Pillow; run from repo root. Not an SDL screenshot."""
import sys, tempfile, random, math
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
sys.path[:0]=[str(ROOT),str(ROOT/'tests')]
from PIL import Image,ImageDraw,ImageFont
from types import SimpleNamespace
import wire_gp as w
from test_core import headless_game
from unittest.mock import patch
from wgpcore.scenery import build_scenery

class Surface:
    def __init__(self,size): self.image=Image.new('RGB',size); self.draw=ImageDraw.Draw(self.image)
    def fill(self,c): self.draw.rectangle((0,0,*self.image.size),fill=c)
    def blit(self,other,pos): self.image.paste(other.image,tuple(map(int,pos)),other.image if other.image.mode=='RGBA' else None)
class Font:
    def __init__(self,size):
        try: self.font=ImageFont.truetype('DejaVuSansMono.ttf',size)
        except OSError: self.font=ImageFont.load_default(size=size)
    def render(self,s,aa,c):
        box=self.font.getbbox(s); im=Image.new('RGBA',(max(1,box[2]),max(1,box[3]+2)),(0,0,0,0)); ImageDraw.Draw(im).text((0,0),s,font=self.font,fill=(*c,255))
        return SimpleNamespace(image=im,get_width=lambda:im.width,get_height=lambda:im.height)
class Draw:
    @staticmethod
    def polygon(s,c,p,width=0): s.draw.polygon([tuple(map(int,x)) for x in p],fill=c if not width else None,outline=c if width else None,width=max(1,width))
    @staticmethod
    def line(s,c,a,b,width=1): s.draw.line([tuple(map(int,a)),tuple(map(int,b))],fill=c,width=max(1,width))
    aaline=line
    @staticmethod
    def lines(s,c,closed,p,width=1):
        pts=[tuple(map(int,x)) for x in p]; s.draw.line(pts+([pts[0]] if closed else []),fill=c,width=width)
    @staticmethod
    def rect(s,c,r,width=0):
        x,y,ww,hh=map(int,r)
        if ww>0 and hh>0:s.draw.rectangle((x,y,x+ww-1,y+hh-1),fill=c if not width else None,outline=c if width else None,width=max(1,width))
    @staticmethod
    def circle(s,c,center,r,width=0):
        x,y=center;s.draw.ellipse((int(x-r),int(y-r),int(x+r),int(y+r)),fill=c if not width else None,outline=c if width else None,width=max(1,width))

def main():
    with tempfile.TemporaryDirectory() as tmp,patch.object(w,'pygame',SimpleNamespace(draw=Draw)):
        tiles=[]; comparisons=[]; random.seed(12)
        for i,c in enumerate(w.CIRCUIT_CATALOG[:6]):
            g=headless_game(Path(tmp)/'profile.json',ai=7,circuit=i); g.scenery_detail=True; g.width,g.height=800,600
            g.font_xs=Font(13); g.font_sm=Font(15); g.font_md=Font(20); g.font_lg=Font(32)
            # For circuit identity, move to a mid-lap view with distinctive scenery.
            targets={'VELOCE':0.02,'ARDENNES':.32,'PACIFICA':.19,'HARBOR':.29,'HIGHLANDS':.38,'VEGAS':.20}
            dist=targets[c['id']]*g.track.total_length
            idx,p,nrm,yaw,y,pitch,bank=g.track.sample_at_distance(dist)
            g.track_idx=idx; g.dist_along=dist; g.car.x,g.car.z=p; g.car.y=y; g.car.heading=yaw; g.car.pitch=pitch; g.car.roll=bank; g._snap_camera_to_car()
            for j,ai in enumerate(g.ai_cars):
                ai.dist_along=(dist+18+j*16)%g.track.total_length; ai.lat_offset=(-1 if j%2==0 else 1)*2.4; ai.prev_lat=ai.lat_offset; ai._sync_world_pose(.016)
            g.render_mode_idx=1; g.camera_mode=0; g.screen=Surface((800,600)); g.render_world()
            tiles.append((c['id'],g.screen.image.copy()))
            if i in (0,5):
                g.render_mode_idx=0; g.screen=Surface((800,600)); g.render_world(); comparisons.append((c['id'],tiles[-1][1],g.screen.image.copy()))
        canvas=Image.new('RGB',(1224,3*480+62),(14,21,30)); d=ImageDraw.Draw(canvas); f=Font(21).font; sm=Font(14).font
        d.text((20,11),'WIRE GP v1.7.0 | six circuit environments',font=f,fill=(234,243,250)); d.text((20,38),'Offline raster preview of game draw calls (Pillow adapter; not SDL screenshots)',font=sm,fill=(158,181,196))
        for j,(name,im) in enumerate(tiles):
            x=12+(j%2)*606;y=62+(j//2)*480
            canvas.paste(im.resize((600,450),Image.Resampling.LANCZOS),(x,y+24)); d.text((x,y+2),name,font=sm,fill=(234,243,250))
        canvas.save(ROOT/'images/15_scenery_v170_preview.png',optimize=True)
        canvas=Image.new('RGB',(1224,2*480+62),(14,21,30)); d=ImageDraw.Draw(canvas)
        d.text((20,11),'WIRE GP v1.7.0 | rendering modes',font=f,fill=(234,243,250)); d.text((20,38),'Offline raster preview of game draw calls (Pillow adapter; not SDL screenshots)',font=sm,fill=(158,181,196))
        for j,(name,solid,wire) in enumerate(comparisons):
            for k,(label,im) in enumerate((('GP1 SOLID',solid),('WIREFRAME',wire))):
                x=12+k*606;y=62+j*480
                canvas.paste(im.resize((600,450),Image.Resampling.LANCZOS),(x,y+24)); d.text((x,y+2),name+' / '+label,font=sm,fill=(234,243,250))
        canvas.save(ROOT/'images/16_render_modes_v170_preview.png',optimize=True)

if __name__ == "__main__":
    main()
