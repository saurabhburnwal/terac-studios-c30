"""Local photographic pattern cutting and print registration for the drop."""
import argparse
from pathlib import Path
import cv2
import numpy as np
from PIL import Image
from apparel import (Shot, ROOT, OUTPUT, BLUE, CREAM, PI, text_plate, stamp, seal, serial,
                     rosette, motto, tex, clip, smooth, ridge, sin, cos, exp, wave, neck_name, neck_size)

base = np.asarray(Image.open(ROOT/'blender/studio/fleece-base.png').convert('RGB'))[:,768:].copy()
chroma = base[:,:,0].astype('float32')-base[:,:,2]
alpha = np.uint8(255*(chroma>13))
# Smooth only the one-pixel colour transition at the photographic edge.
alpha = cv2.medianBlur(alpha,3)
Y,X = np.mgrid[:1024,:768].astype('float32')
# Recover the shoulder under the hood using unprinted cloth just below the hood.
hoodx = [194,209,231,267,299,337,366,391,414,448,484,524,554,572]
hoody = [150,171,193,222,244,264,280,285,275,257,234,209,184,151]
hood_edge = np.interp(X,hoodx,hoody)
replacement = smooth((hood_edge+108-Y)/55)*smooth((X-183)/27)*smooth((584-X)/27)
sx=clip(382+(X-382)*.85,193,576)
sy=318+Y*.59+9*cos(X*.015)
spare = tex(base,sx,sy).astype('float32')
spare += (5.6*ridge(Y-140,87)-4*ridge(X-507,35)+2.1*sin(X*.03+Y*.007))[:,:,None]
blank=clip(base*(1-replacement[:,:,None])+spare*replacement[:,:,None],0,255).astype('uint8')

def oxford_base(pic):
    m=np.zeros(pic.shape[:2],np.uint8)
    for pts in [[(97,299),(110,307),(128,324),(151,344),(177,371)],
                [(664,300),(652,307),(633,325),(614,344),(593,370)]]:
        cv2.polylines(m,[np.asarray(pts,np.int32)],False,255,11,cv2.LINE_AA)
    filled=cv2.inpaint(pic,m,4.0,cv2.INPAINT_TELEA)
    soft=cv2.GaussianBlur(filled,(0,0),1.15)
    return cv2.addWeighted(soft,.72,filled,.28,0)

oxford=oxford_base(blank)

edgeys=[298,340,370,420,490,555,625,682,723,751,787,810,835,863,878,895,918,942]
outer_left=[99,85,78,66,51,39,29,21,16,13,13,13,14,22,32,32,32,35]
inner_left=[169,175,178,178,177,173,168,163,157,152,147,149,138,124,118,114,112,110]
outer_right=[664,675,683,695,709,721,733,739,744,746,749,750,749,743,733,732,732,730]
inner_right=[602,598,597,596,595,594,596,600,603,606,610,612,623,636,646,650,652,654]
body_left=[178,178,178,177,176,174,169,164,160,158,158,162,172,179,181,181,183,183]
body_right=[596,596,596,595,594,594,595,598,600,604,605,601,591,586,585,583,583,583]


class Garment(Shot):
    def __init__(self,k,back,scale):
        super().__init__(k,back,scale)
        self.xscale=.945 if self.shirt else .91 if self.long else 1.034 if self.black else 1.01
        self.yscale=.87 if self.long else .94 if self.shirt else .91
        self.neck=(58 if self.back else 50) if self.shirt else 67 if self.long else 70
        self.depth=18 if self.back else 60 if self.shirt else 65
        self.top=157 if self.long else 160 if self.shirt else 171
        self.cx=401 if not self.back else 398
        self.nphase=1.3 if self.back else .1
        self.seams=[]
        for s in [-1,1]:
            z=np.linspace(0,1,240)
            x,y=self.sleeve_src(s,z,np.zeros_like(z))
            self.seams.append((y,x))
        self.tint=np.array((34,33,32) if self.black else (224,216,200),dtype='float32')

    def placement(self,x,y):
        # Spread the three cuts differently at shoulder and hem without stretching the photo grain.
        f=clip((y-137)/710,0,1)
        w=.98+.020*sin(PI*f)+(.028 if self.shirt else .008)*f
        asym=(3.5 if self.back else -3.0)*sin(PI*f)+2.3*sin(f*8+self.nphase)
        if self.shirt:
            w=w*(1-.105*(1-smooth((y-287)/119)))
        X=self.cx+(x-382)*self.xscale*w+asym
        Y=self.top+(y-137)*self.yscale + .010*(x-382)*sin(PI*f)+2.6*sin((x-382)*.02+self.nphase)*f
        if self.shirt:
            Y+=24*(1-clip(np.abs(x-382)/220,0,1)**3)*smooth((f-.80)/.2)
        return X,Y

    def source_at(self,X,Y):
        x=(X-self.cx)/self.xscale+382
        y=(Y-self.top)/self.yscale+137
        for _ in range(3):
            xx,yy=self.placement(x,y)
            x+=(X-xx)/self.xscale
            y+=(Y-yy)/self.yscale
        return x,y

    def sleeve_src(self,s,u,v):
        a,b=(outer_left,inner_left) if s<0 else (outer_right,inner_right)
        start=300+69*u
        if self.long:
            end=943+u*0
        else:
            end=639+28*u+12*sin(PI*u+.73*s)
        y=(1-v)*start+v*end
        A=np.interp(y,edgeys,a)+s*3.0
        B=np.interp(y,edgeys,b)-s*.9
        x=A+(B-A)*u
        return x,y

    def sleeve_shape(self,s,u,v):
        x,y=self.sleeve_src(s,u,v)
        X,Y=self.placement(x,y)
        if not self.long:
            x0,y0=self.placement(*self.sleeve_src(s,u,0*v))
            # Retain the photographed sleeve head, then shear the short sleeve outward.
            edgeX=self.cx+s*((328 if self.shirt else 352)-(69 if self.shirt else 83)*u)
            edgeY=(377 if self.shirt else 389)+u*(79 if self.shirt else 65)+s*4+2*sin(PI*2*u+.7*s)
            X=x0*(1-v)+edgeX*v+s*((-5 if self.shirt else -1.4)*sin(PI*v)*(1-u)+2.2*sin(PI*u)*v)
            Y=y0*(1-v)+edgeY*v-4.1*sin(PI*u)*v + (4.4 if self.shirt else 2.7)*sin(PI*v)*(1-u)
        return X,Y,8+3.0*sin(PI*u)+.4*cos(PI*v)

    def textile_color(self,f,x,y,knit=True):
        f=f.astype('float32')
        lum=f[:,:,0]*.30+f[:,:,1]*.59+f[:,:,2]*.11
        if self.black:
            # Pigment-dyed jersey retains glancing light in the cotton nap.
            value=31.5+ .46*(lum-204)+.10*np.maximum(lum-206,0)
            c=clip(value,10,72)[:,:,None]+np.array((1.7,1.3,1.0))
        elif self.shirt:
            c=clip((f*.56+lum[:,:,None]*.44)*.91+29,0,251)
        else:
            c=f*.92+np.array((14.2,16.8,18.8))
        if self.shirt:
            grain=.95*sin(x*3.76+.16*sin(y*.06))+.77*cos(y*4.15+.20*sin(x*.07))
            c+=grain[:,:,None]
        elif not self.long:
            col=x/1.23+.3*sin(y*.03+x*.009)
            row=y/1.08+.19*sin(x*.04)
            c+=(.80*cos(2*PI*(row-np.abs(col%1-.5)))+.68*cos(2*PI*col))[:,:,None]
        if self.long and knit:
            u=x/2.58+.42*sin(y*.014+x*.009)+.22*sin(y*.024-x*.031)
            v=y/1.84+.32*sin(x*.023+y*.014)
            loop=cos(2*PI*(v-1.25*np.abs(u%1-.5)))*(.52+.48*sin(PI*(u%1))**1.1)+.4*cos(2*PI*u)
            c+=loop[:,:,None]*5.6
        return c

    def sleeve_paint(self,s,u,v,X,Y):
        x,y=self.sleeve_src(s,u,v)
        c=self.textile_color(tex(oxford if self.shirt else base,x,y),x,y)
        if not self.long:
            c+=(2*ridge(v-.976,.014)-8*ridge(v-.999,.005))[:,:,None]
            for t in (.945,.964) if not self.shirt else (.964,):
                c+=self.sew(v-t,u,101,114,1.5)[:,:,None]
        return c,0,BLUE,tex(alpha,x,y)>115

    def neck_profile(self,x):
        dx=(x-self.cx)/self.neck
        shape=np.sqrt(np.maximum(0,1-dx*dx))
        if self.shirt and not self.back:
            shape=clip(1-np.abs(dx),0,1)**.91
        return self.top+self.depth*shape+.70*dx

    def body_picture(self):
        for top in range(0,self.H,176):
            self.body_strip(top,min(self.H,top+176))

    def body_strip(self,row0,row1):
        Y,X=np.mgrid[row0:row1,:self.W].astype('float32')/self.scale
        x,y=self.source_at(X,Y)
        seam_l=np.where(y<300,-10,np.where(y<=369,np.interp(y,*self.seams[0]),np.interp(y,edgeys,body_left)))
        seam_r=np.where(y<300,778,np.where(y<=369,np.interp(y,*self.seams[1]),np.interp(y,edgeys,body_right)))
        if not self.long:
            take_in=4.0*smooth((y-370)/95)
            seam_l+=take_in;seam_r-=take_in
        garment=(tex(alpha,x,y)>110)&(x>=seam_l-.8)&(x<=seam_r+.8)&(y<916)
        # Original shoulders remain intact outside the hood graft.
        top=np.interp(x,[0,194,215,251,286,314,451,477,516,553,573,767],
                        [155,173,164,152,143,137,137,143,152,165,174,155])
        garment&=(y>=top)
        dx=X-self.cx
        garment&= (np.abs(dx)>self.neck) | (Y>=self.neck_profile(X)-.35)
        hem=833-5*cos((x-382)*.036+self.nphase)-2.2*sin((x-382)*.08)+2.5*sin((x-382)*.018)
        if not self.long: garment &= y<=hem
        f=tex(oxford if self.shirt else blank,x,y)
        if self.back:
            inside=smooth((x-188)/48)*smooth((574-x)/48)*smooth((y-338)/59)*smooth((840-y)/36)
            reverse=tex(blank,764-x+2.4*sin(y*.021),y+4.2*sin(x*.018))
            f=f*(1-inside[:,:,None])+reverse*inside[:,:,None]
        c=self.textile_color(f,x,y)
        u=(x-167)/432
        if not self.long:
            hem_factor=y-hem
            c+=(3*ridge(hem_factor+4,3)-8*ridge(hem_factor,.95))[:,:,None]
            for row in ((-9,-6.5) if not self.shirt else (-5.1,)):
                c+=self.sew(hem_factor-row,u,434,1,1.42)[:,:,None]
        if self.shirt:
            # Topstitch follows the newly set sleeve from the shoulder down into the armhole.
            arm=np.abs(dx)-(146+43*smooth((Y-180)/155))
            reach=smooth((Y-166)/15)*smooth((391-Y)/32)
            c+=((3.7*ridge(arm+1.1,1.4)-5.8*ridge(arm-.8,1.3)+self.sew(arm+2.5,Y/242,242,1,.85))*reach)[:,:,None]
            if not self.back:
                # Five-sided patch pocket, folded mouth and independent topstitch.
                pcx=self.cx+87
                localx=X-pcx
                ptop=305+.025*localx+.6*sin(localx*.058)
                bottom=ptop+89-11*clip((np.abs(localx)-29)/13,0,1)
                wall=np.abs(localx)-42.7
                dist=np.maximum(np.maximum(ptop-Y,Y-bottom),wall)
                patch=smooth((.7-dist)/1.05)
                sample=self.textile_color(tex(blank,x+22,y+146),x,y,False)
                sample=sample*.47+c*.53+1.45
                c=c*(1-patch[:,:,None])+sample*patch[:,:,None]
                sew=(4.5*ridge(dist+.2,.68)-8.8*ridge(dist-1.05,1.05)
                    +self.sew(dist+2.25,(X+Y)/220,220,1,.95))
                c+=sew[:,:,None]
                c+=((2.6*ridge(Y-ptop-9,.8)-3.8*ridge(Y-ptop-10.2,.74))*smooth(-wall/2))[:,:,None]
            if self.back:
                seam=295+5.3*cos(dx/208*PI)
                c+=(3.8*ridge(Y-seam+1.3,1.05)-8.2*ridge(Y-seam-1.1,1.12)+self.sew(Y-seam-3,u,425,1,1.55))[:,:,None]
                pleat=(6.9*ridge(dx+11,3.7)-10.7*ridge(dx+14,2.3)+5.3*ridge(dx-11,3.4)-7.2*ridge(dx-8.2,2.3))
                c+=(pleat*smooth((Y-seam-1)/3)*exp(-np.maximum(Y-seam,0)/96))[:,:,None]
            else:
                band=dx-1.1*sin((Y-260)/114)
                c+=(4*ridge(band+8.7,1.4)-13.3*ridge(band-8.9,1.2)+3.4*ridge(band-6.7,1.1)
                    +self.sew(band+5.8,Y/580,580,1,1.30)+self.sew(band-5.8,Y/580,580,1,1.30))[:,:,None]
        self.rgb[row0:row1][garment]=clip(c[garment],0,255)
        self.height[row0:row1][garment]=(10.6+2.2*ridge(dx,168)+.6*sin(y*.014))[garment]
        px=X+.72*sin(Y*.018)+.28*sin(X*.035)
        py=Y+1.3*sin(X*.019+Y*.003)+.005*dx
        mask=0*X
        if not self.back:
            cy=326 if self.shirt else 330 if self.long else 333
            cx=self.cx+87
            if self.black:
                mask=self.overlay(px,py,seal,cx,cy,61,61)
            else:
                w=48 if self.shirt else 65 if self.long else 70
                if self.long:
                    qx,qy=np.abs(px-cx)-w/2-2.1,np.abs(py-cy)-w*.175-2.2
                    dist=np.hypot(np.maximum(qx,0),np.maximum(qy,0))+np.minimum(np.maximum(qx,qy),0)-1.1
                    patch=smooth((1-dist)/1.3)
                    detail=(1.8*sin(px*4.8)+1.2*cos(py*4.6)-3.6*ridge(dist+1.4,.52))
                    c=c*(1-patch[:,:,None])+ (np.array((226,217,196))+detail[:,:,None])*patch[:,:,None]
                    c+=(-11*ridge(dist-.75,1)+4*ridge(dist+.5,.7))[:,:,None]
                    self.rgb[row0:row1][garment]=clip(c[garment],0,255)
                mask=self.overlay(px,py,stamp,cx,cy,w,w*.35)
        elif self.black:
            mask=self.overlay(px,py,motto,self.cx,329,231,231*motto.shape[0]/motto.shape[1])
        elif not self.long:
            mask=self.overlay(px,py,serial,self.cx,237 if self.shirt else 234,54,54*serial.shape[0]/serial.shape[1])
            if not self.shirt:
                mask=np.maximum(mask,self.overlay(px,py,rosette,self.cx,260,25,25))
        self.cover[row0:row1][garment]=mask[garment];self.ink[row0:row1][garment]=CREAM if self.black else BLUE

    def ring(self,u,v):
        a=(u-.5)*PI
        width=9.7 if self.long else 8.4
        X=self.cx+(self.neck-width*(1-v))*sin(a)
        Y=self.top+(self.depth-(width+2)*(1-v))*cos(a)+.70*sin(a)+.7*sin(a*3)*cos(a)
        return X,Y,14.5+2*sin(v*PI)+2*(1-v)

    def ring_paint(self,u,v,x,y):
        xs=204+353*u
        ys=851+43*v+2*cos(PI*2*u)
        plane=self.textile_color(tex(base,xs,ys),xs,ys,False)
        p=u*123+.075*sin(PI*u*13)
        plane+=(3.1*cos(2*PI*p)-4.8*ridge(v-.98,.076)+2.8*ridge(v-.18,.15))[:,:,None]
        return plane,0,BLUE

    def facing(self,u,v):
        a=(u-.5)*PI
        X=self.cx+self.neck*sin(a)
        up=self.top-7.5*cos(a)+.70*sin(a)
        bot=self.neck_profile(X)+.7*cos(a)+1.2
        return X,up+(bot-up)*v,4.4+1.8*(1-v)

    def facing_paint(self,u,v,x,y):
        f=tex(base,205+346*u,398+105*v)
        c=self.textile_color(f,x,y,False)*(.88-.16*v+.04*ridge(v-.07,.042))[:,:,None]
        c+=(2.6*ridge(v-.09,.033)-4.7*ridge(v-.14,.022))[:,:,None]
        patch=smooth((15.1-np.abs(x-self.cx))/.7)*smooth((9.3-np.abs(y-self.top-14))/.8)
        c=c*(1-patch[:,:,None])+(np.array((64,61,59) if self.black else (199,187,165))+1.7*cos(y[:,:,None]*4))*patch[:,:,None]
        label=self.overlay(x,y,neck_name,self.cx,self.top+10.8,19.6,5)+self.overlay(x,y,neck_size,self.cx,self.top+17.7,19,2.25)
        c=c*(1-label[:,:,None])+label[:,:,None]*(169 if self.black else 96)
        return c,0,BLUE

    def leaf(self,s,u,v):
        ax=31+25*u;ay=-3+4*u
        bx=4+61*u;by=55+20*u
        X=self.cx+s*(ax*(1-v)+bx*v+1.9*sin(v*PI))
        Y=self.top+ay*(1-v)+by*v-4.2*sin(PI*u)*(1-v)
        return X,Y,18+7.7*sin(PI*v)+3.7*(1-u)+2.3*sin(u*PI)

    def leaf_paint(self,u,v,x,y):
        c=self.textile_color(tex(base,241+142*u,363+125*v),x,y,False)
        c+=(self.sew(v-.961,u,66,68,1.15)+self.sew(u-.956,v,72,43,1.25)-3.3*ridge(v-.995,.016))[:,:,None]
        return c,0,BLUE

    def render(self):
        for s in (-1,1):
            self.panel(lambda u,v:self.sleeve_shape(s,u,v),lambda *p:self.sleeve_paint(s,*p),79,93)
        if not self.back:self.panel(self.facing,self.facing_paint,89,18)
        self.body_picture()
        if not self.shirt:
            self.panel(self.ring,self.ring_paint,113,21)
        elif self.back:
            def stand(u,v):
                t=2*u-1
                x=self.cx+(self.neck+3)*t*(1+.10*v)
                y=self.top-4.5*(1-t*t)+1.2*t+(19+6.5*(1-t*t))*v
                return x,y,17.8+2.6*sin(v*PI)+1.8*v
            self.panel(stand,self.leaf_paint,73,19)
        else:
            for s in (-1,1):
                self.panel(lambda u,v:self.leaf(s,u,v),self.leaf_paint,61,27)
            for y in np.linspace(self.top+70,789,8):
                self.button(self.cx+1.1*sin((y-260)/114),y)
        return self.studio()


def main():
    parser=argparse.ArgumentParser()
    parser.add_argument('views',nargs='*')
    parser.add_argument('--output',type=Path,default=OUTPUT)
    parser.add_argument('--preview',action='store_true')
    args=parser.parse_args()
    args.output.mkdir(exist_ok=True,parents=True)
    for name in args.views or [k+'-'+v for k in ['tee-ecru','tee-black','shirt','jumper'] for v in ['front','back']]:
        item,view=name.rsplit('-',1)
        if item not in ('tee-ecru','tee-black','shirt','jumper') or view not in ('front','back'):raise ValueError(name)
        im=Garment(item,view=='back',1 if args.preview else 2.2).render()
        if not args.preview:im=im.resize((1600,2000),Image.Resampling.LANCZOS)
        im.save(args.output/(name+'.jpg'),quality=90,subsampling=0,optimize=True)
        print(name,flush=True)

if __name__=='__main__':
    main()
