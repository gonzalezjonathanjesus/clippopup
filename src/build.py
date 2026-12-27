import json, struct
import os
OUT=os.path.join(os.path.dirname(os.path.abspath(__file__)),"..","device")

class P:
    def __init__(s): s.boxes=[]; s.lines=[]; s.n=0
    def add(s, maxclass, rect, text=None, ni=1, no=1, ot=None, pres=None, **kw):
        s.n+=1; i=f"obj-{s.n}"
        b={"id":i,"maxclass":maxclass,"numinlets":ni,"numoutlets":no,
           "outlettype":ot if ot is not None else [""]*no,"patching_rect":rect}
        if text is not None: b["text"]=text
        if pres: b["presentation"]=1; b["presentation_rect"]=pres
        b.update(kw); s.boxes.append({"box":b}); return i
    def obj(s, text, rect, ni=1, no=1, ot=None, **kw): return s.add("newobj", rect, text, ni, no, ot, **kw)
    def msg(s, text, rect): return s.add("message", rect, text, 2, 1, [""])
    def com(s, text, rect, pres=None, **kw): return s.add("comment", rect, text, 1, 0, [], pres, **kw)
    def c(s, a, ao, b, bi): s.lines.append({"patchline":{"source":[a,ao],"destination":[b,bi]}})
    def patcher(s, rect, pres=True, **kw):
        d={"fileversion":1,"appversion":{"major":8,"minor":6,"revision":0,"architecture":"x64","modernui":1},
           "classnamespace":"box","rect":rect,"openinpresentation":1 if pres else 0,
           "default_fontsize":12.0,"default_fontname":"Arial","gridsize":[15.0,15.0],
           "boxes":s.boxes,"lines":s.lines}
        d.update(kw); return d

# ---------------- popup subpatcher ----------------
q=P()
inl=q.add("inlet",[20,10,30,30],None,0,1,[""])
rwin=q.obj("r ---popwin",[400,10,80,22],0,1)
tp=q.obj("thispatcher",[400,80,80,22],1,2,["",""])
q.c(rwin,0,tp,0)
key=q.obj("key",[520,10,60,22],0,4,["int","int","int","int"])
kx=q.obj("expr ($i1==27)||($i1>=65&&$i1<=90)||($i1>=97&&$i1<=122)",[520,30,330,22],1,1)
sel=q.obj("sel 1",[520,55,50,22],2,2,["bang",""])
wc=q.msg("wclose",[520,70,50,22])
q.c(key,0,kx,0); q.c(kx,0,sel,0); q.c(sel,0,wc,0); q.c(wc,0,tp,0)
z0=q.msg("0",[580,70,30,22]); sst=q.obj("s ---state",[580,100,70,22],1,0,[])
q.c(sel,0,z0,0); q.c(z0,0,sst,0)
rfb=q.msg("bang",[640,70,40,22]); srf=q.obj("s ---refocus",[640,100,80,22],1,0,[])
q.c(sel,0,rfb,0); q.c(rfb,0,srf,0)

dev=q.obj("live.thisdevice",[20,35,100,22],1,3,["bang","int","int"])
tinit=q.obj("t b b",[20,60,40,22],1,2,["bang","bang"])
q.c(dev,0,tinit,0)
pmsg=q.msg("path live_set view",[20,85,120,22])
lpv=q.obj("live.path",[20,110,100,22],1,3,["","",""])
dprop=q.msg("property detail_clip",[150,85,130,22])
lp=q.obj("live.observer",[20,140,100,22],2,2)
q.c(tinit,1,dprop,0); q.c(dprop,0,lp,0)
q.c(tinit,0,pmsg,0); q.c(pmsg,0,lpv,0); q.c(lpv,0,lp,1)
rref=q.obj("r ---refresh",[150,110,80,22],0,1); q.c(rref,0,lp,0)
dbg=q.obj("print ClipPopup",[300,10,100,22],1,0,[])
q.c(lp,0,dbg,0)
lo=q.obj("live.object",[20,520,90,22],2,1)
q.c(lp,0,lo,1)
# no-clip label
rid=q.obj("route id",[230,120,60,22],1,2)
s0=q.obj("sel 0",[230,150,45,22],2,2,["bang",""])
none=q.msg("set (sin clip seleccionado)",[230,180,170,22])
q.c(lp,0,rid,0); q.c(rid,0,s0,0); q.c(s0,0,none,0)
q.c(lo,0,dbg,0)

# UI ------------------------------------------------------------
Y=[1.0,0.82,0.18,1.0]; TXT=[0.92,0.92,0.92,1.0]; DIM=[0.62,0.62,0.64,1.0]; DARK=[0.1,0.1,0.11,1.0]
FB="Ableton Sans Bold"; FM="Ableton Sans Medium"
W,H=150,196
name=q.com("(sin clip seleccionado)",[600,180,250,20],[8,5,120,16],fontname=FB,fontsize=10.5)
q.c(none,0,name,0)

def observer(prop, x):
    m=q.msg(f"property {prop}",[x,200,110,22])
    o=q.obj("live.observer",[x,240,100,22],2,2)
    q.c(dev,0,m,0); q.c(m,0,o,0); q.c(lp,0,o,1)
    ps=q.obj("prepend set",[x,270,80,22])
    q.c(o,0,ps,0); return o,ps

def pv(long, short, ptype, **extra):
    v={"parameter_longname":long,"parameter_shortname":short,"parameter_type":ptype,"parameter_invisible":2}
    v.update(extra); return {"valueof":v}

# nombre (una linea, cortado con ...)
o,ps=observer("name",20)
tsy=q.obj("tosymbol",[20,300,60,22])
tss=q.obj("t s s",[20,315,40,22],1,2,["",""])
rx=q.obj("regexp ^(.{16}).+$ @substitute %1…",[20,330,230,22],1,5)
psn=q.obj("prepend set",[20,360,80,22])
q.c(o,0,tsy,0); q.c(tsy,0,tss,0); q.c(tss,1,psn,0); q.c(tss,0,rx,0); q.c(rx,0,psn,0); q.c(psn,0,name,0)

# ---- columna izquierda: Warp + Pitch ----
wt=q.add("live.text",[600,515,44,20],"Warp",1,2,["",""],[8,172,65,15],varname="cp_warp",parameter_enable=1,mode=1,
    texton="Warp",activebgoncolor=Y,activetextoncolor=DARK,textcolor=TXT,fontname=FM,
    saved_attribute_attributes=pv("cp_warp","Warp",2,parameter_enum=["off","on"],parameter_mmax=1))
modes=["Beats","Tones","Texture","Re-Pitch","Complex","REX","Complex Pro"]
wm=q.add("live.menu",[660,515,110,20],None,1,3,["","","float"],[77,172,65,15],varname="cp_warpmode",parameter_enable=1,
    textcolor=TXT,fontname=FM,saved_attribute_attributes=pv("cp_warpmode","Warp Mode",2,parameter_enum=modes,parameter_mmax=6))
o,ps=observer("warping",500); q.c(ps,0,wt,0)
o,ps=observer("warp_mode",620); q.c(ps,0,wm,0)
pw=q.obj("prepend set warping",[600,545,120,22]); q.c(wt,0,pw,0); q.c(pw,0,lo,0)
pm=q.obj("prepend set warp_mode",[740,545,140,22]); q.c(wm,0,pm,0); q.c(pm,0,lo,0)

tdl=q.add("live.dial",[940,40,60,70],None,1,2,["","float"],[85,32,52,50],varname="cp_transpose",parameter_enable=1,
    shownumber=0,activedialcolor=Y,activeneedlecolor=TXT,textcolor=DIM,fontname=FM,
    saved_attribute_attributes=pv("cp_transpose","Pitch",1,parameter_mmin=-48.0,parameter_mmax=48.0,parameter_unitstyle=7))
def numbox(long, short, rect, pres, **extra):
    return q.add("live.numbox",rect,None,1,2,["","float"],pres,varname=long,parameter_enable=1,
        activeslidercolor=Y,textcolor=TXT,fontname=FM,
        saved_attribute_attributes=pv(long,short,1,**extra))
tnb=numbox("cp_transpose_nb","St",[940,120,44,17],[83,88,56,17],parameter_mmin=-48.0,parameter_mmax=48.0,parameter_unitstyle=7)
dnb=numbox("cp_detune","Ct",[1000,120,44,17],[83,110,56,17],parameter_mmin=-50.0,parameter_mmax=50.0,parameter_unitstyle=9,parameter_units="%d ct")
o,ps=observer("pitch_coarse",260); q.c(ps,0,tdl,0); q.c(ps,0,tnb,0); oc=o
pt=q.obj("prepend set pitch_coarse",[600,365,150,22]); q.c(tdl,0,pt,0); q.c(tnb,0,pt,0); q.c(pt,0,lo,0)
# sincronizar perilla <-> caja de semitonos directamente en la interfaz
d2n=q.obj("prepend set",[760,365,80,22]); n2d=q.obj("prepend set",[850,365,80,22])
q.c(tdl,0,d2n,0); q.c(d2n,0,tnb,0); q.c(tnb,0,n2d,0); q.c(n2d,0,tdl,0)
o,ps=observer("pitch_fine",380); q.c(ps,0,dnb,0)
pf=q.obj("prepend set pitch_fine",[600,455,140,22]); q.c(pf,0,lo,0)
# cents con arrastre de semitono en ambas direcciones.
# Bajando: Live ya lo hace solo (al recibir -50 baja un semitono y deja +49).
# Subiendo: la caja llega a 50; ahi subimos un semitono y dejamos -49 (simetrico a Live).
sp=q.obj("split -50 49",[600,600,80,22],3,2)
q.c(dnb,0,sp,0); q.c(sp,0,pf,0)
upb=q.obj("t b",[600,660,30,22],1,1,["bang"]); q.c(sp,1,upb,0)
upc=q.obj("i",[600,690,30,22],2,1,["int"]); q.c(upb,0,upc,0); q.c(oc,0,upc,1); q.c(tdl,0,upc,1); q.c(tnb,0,upc,1)
upmax=q.obj("sel 48",[600,720,50,22],2,2,["bang",""]); q.c(upc,0,upmax,0)
f49=q.msg("set pitch_fine 49",[600,750,110,22]); q.c(upmax,0,f49,0); q.c(f49,0,lo,0)
upt=q.obj("t b i",[660,750,40,22],1,2,["bang","int"]); q.c(upmax,1,upt,0)
upp=q.obj("+ 1",[700,780,40,22],2,1,["int"]); q.c(upt,1,upp,0)
pcs=q.obj("prepend set pitch_coarse",[700,810,150,22]); q.c(upp,0,pcs,0); q.c(pcs,0,lo,0)
fm49=q.msg("set pitch_fine -49",[600,810,110,22]); q.c(upt,0,fm49,0); q.c(fm49,0,lo,0)

# ---- columna derecha: Gain ----
gsl=q.add("live.slider",[900,40,40,150],None,1,2,["","float"],[12,32,52,118],varname="cp_gain",
    parameter_enable=1,showname=1,shownumber=0,textcolor=DIM,slidercolor=Y,trioncolor=Y,fontname=FM,
    saved_attribute_attributes=pv("cp_gain","Gain",0,parameter_mmin=0.0,parameter_mmax=1.0,parameter_unitstyle=1))
gdb=q.com("-",[810,245,80,20],[2,146,72,16],textjustification=1,fontname=FB,fontsize=10.0)
o,ps=observer("gain",140); q.c(ps,0,gsl,0)
tfb=q.obj("t f b",[140,300,40,22],1,2,["float","bang"])
dl=q.obj("deferlow",[180,330,60,22])
gq=q.msg("get gain_display_string",[180,360,150,22])
q.c(o,0,tfb,0); q.c(tfb,1,dl,0); q.c(dl,0,gq,0); q.c(gq,0,lo,0)
rg=q.obj("route gain_display_string",[20,555,150,22],1,2)
psg=q.obj("prepend set",[20,585,80,22])
q.c(lo,0,rg,0); q.c(rg,0,psg,0); q.c(psg,0,gdb,0)
pg=q.obj("prepend set gain",[600,275,110,22]); q.c(gsl,0,pg,0); q.c(pg,0,lo,0)

xb=q.add("toggle",[700,10,22,22],None,1,1,["int"],[128,5,16,16],bgcolor=[1.0,0.82,0.18,1.0],checkedcolor=[0.1,0.1,0.11,1.0],uncheckedcolor=[0.1,0.1,0.11,1.0],parameter_enable=0)
xt=q.obj("t b",[700,40,30,22],1,1,["bang"]); q.c(xb,0,xt,0); q.c(xt,0,wc,0); q.c(xt,0,z0,0); q.c(xt,0,rfb,0)

for bx in q.boxes:
    if bx["box"]["maxclass"]=="comment": bx["box"]["textcolor"]=[0.92,0.92,0.92,1.0]
popup=q.patcher([100,100,W,H],toolbarvisible=0,enablehscroll=0,enablevscroll=0,locked_bgcolor=[0.1,0.1,0.11,0.82],bgcolor=[0.1,0.1,0.11,0.82],editing_bgcolor=[0.1,0.1,0.11,0.82])

# ---------------- main device ----------------
m=P()
pin=m.obj("plugin~",[20,400,60,22],2,2,["signal","signal"])
pout=m.obj("plugout~",[20,440,60,22],2,2,["signal","signal"])
m.c(pin,0,pout,0); m.c(pin,1,pout,1)

btn=m.add("live.toggle",[20,20,30,30],None,1,1,[""],[10,10,40,40],varname="Mostrar",
    parameter_enable=1,
    saved_attribute_attributes={"valueof":{"parameter_longname":"Mostrar","parameter_shortname":"Mostrar",
        "parameter_type":2,"parameter_enum":["off","on"],"parameter_mmax":1}})
m.com("Mostrar ventana",[60,20,110,20],[55,12,110,18])
m.com("Mapeá una tecla: Cmd/Ctrl+K",[60,40,170,20],[55,30,110,30],fontsize=9.0,linecount=2)
rt=m.obj("route bang 1",[20,55,80,22],1,3)
t4=m.obj("t b b b b",[20,170,80,22],1,4,["bang"]*4)
tb=m.obj("t b",[20,70,30,22],1,1,["bang"]); 
st=m.obj("i",[20,100,30,22],2,1,["int"]); rst=m.obj("r ---state",[60,70,70,22],0,1)
sl=m.obj("sel 0 1",[20,130,60,22],3,3,["bang","bang",""])
m.c(btn,0,tb,0); m.c(tb,0,st,0); m.c(rst,0,st,1); m.c(st,0,sl,0)
m.c(sl,0,t4,0)
on=m.msg("1",[140,100,30,22]); m.c(sl,0,on,0); sst=m.obj("s ---state",[140,130,70,22],1,0,[]); m.c(on,0,sst,0)
cl=m.msg("wclose",[440,100,50,22]); off=m.msg("0",[500,100,30,22])
m.c(sl,1,cl,0); m.c(sl,1,off,0); m.c(off,0,sst,0)
ms=m.obj("mousestate",[200,140,80,22],1,5,["int","int","int","int","int"])
m.c(t4,3,ms,0); m.c(t4,1,ms,0)
tx=m.obj("t i i",[200,180,40,22],1,2,["int","int"])
ty=m.obj("t i i",[280,180,40,22],1,2,["int","int"])
m.c(ms,1,tx,0); m.c(ms,2,ty,0)
ax0=m.obj("- 75",[200,215,40,22],2,1,["int"]); ax1=m.obj("+ 75",[245,215,45,22],2,1,["int"])
ay0=m.obj("- 98",[295,215,40,22],2,1,["int"]); ay1=m.obj("+ 98",[340,215,45,22],2,1,["int"])
pk=m.obj("pack 0 0 0 0",[200,250,150,22],4,1)
m.c(tx,0,ax0,0); m.c(tx,1,ax1,0); m.c(ty,0,ay1,0); m.c(ty,1,ay0,0)
m.c(ax0,0,pk,0); m.c(ay0,0,pk,1); m.c(ax1,0,pk,2); m.c(ay1,0,pk,3)
wmsg=m.msg("window size $1 $2 $3 $4, window flags float, window flags nogrow, window flags nozoom, window flags notitle, window exec",[200,285,330,36])
m.c(pk,0,wmsg,0)
s1=m.obj("s ---popwin",[200,330,80,22],1,0,[])
m.c(wmsg,0,s1,0); m.c(cl,0,s1,0)
op=m.msg("open",[110,140,40,22]); pc=m.obj("pcontrol",[110,175,60,22],1,1)
m.c(t4,2,op,0); m.c(op,0,pc,0)
pp=m.obj("p popup",[110,210,60,22],1,0,[],patcher=popup)
m.c(pc,0,pp,0)
fr=m.msg("front",[20,140,40,22]); m.c(t4,0,fr,0); m.c(fr,0,s1,0)
rb=m.msg("bang",[60,170,40,22]); sref=m.obj("s ---refresh",[60,200,80,22],1,0,[])
m.c(t4,0,rb,0); m.c(rb,0,sref,0)

rrf=m.obj("r ---refocus",[600,20,80,22],0,1)
dl1=m.obj("del 80",[600,50,50,22],2,1,["bang"])
gq=m.msg("get focused_document_view",[600,80,170,22])
ltd=m.obj("live.thisdevice",[800,20,100,22],1,3,["bang","int","int"])
pv=m.msg("path live_app view",[800,50,120,22]); lpa=m.obj("live.path",[800,80,80,22],1,3,["","",""])
lob=m.obj("live.object",[600,120,80,22],2,1)
rfv=m.obj("route focused_document_view",[600,150,170,22],1,2)
pcf=m.obj("prepend call focus_view",[600,180,150,22])
dl2=m.obj("deferlow",[600,210,60,22])
m.c(rrf,0,dl1,0); m.c(dl1,0,gq,0); m.c(gq,0,lob,0)
m.c(ltd,0,pv,0); m.c(pv,0,lpa,0); m.c(lpa,0,lob,1)
m.c(lob,0,rfv,0); m.c(rfv,0,pcf,0); m.c(pcf,0,dl2,0); m.c(dl2,0,lob,0)
pr=m.obj("print ClipPopup-focus",[780,150,130,22],1,0,[]); m.c(lob,0,pr,0)
# refocus after opening and after closing from Live
rfo=m.msg("bang",[60,230,40,22]); srf=m.obj("s ---refocus",[60,260,80,22],1,0,[])
m.c(t4,0,rfo,0); m.c(sl,1,rfo,0); m.c(rfo,0,srf,0)
# ---- arrastrar la ventana desde la barra del nombre ----
# mousestate en modo poll (solo mientras la ventana esta abierta) reporta boton, x, y, dx, dy.
# Si se aprieta el boton dentro de la barra superior (sin la X), la ventana sigue al mouse.
rst2=m.obj("r ---state",[1000,300,70,22],0,1)
psel=m.obj("sel 0 1",[1000,330,60,22],3,3,["bang","bang",""])
npoll=m.msg("nopoll",[1000,360,50,22]); poll=m.msg("poll",[1060,360,40,22])
m.c(rst2,0,psel,0); m.c(psel,0,npoll,0); m.c(psel,1,poll,0)
mp=m.obj("mousestate",[1000,400,80,22],1,5,["int","int","int","int","int"])
m.c(npoll,0,mp,0); m.c(poll,0,mp,0)
# lista: b prevb x y L T dx dy
big=m.obj("pack 0 0 0 0 0 0 0 0",[1000,470,200,22],8,1)
bt=m.obj("t i i",[1000,440,40,22],1,2,["int","int"])
m.c(mp,4,big,7); m.c(mp,3,big,6); m.c(mp,2,big,3); m.c(mp,1,big,2)
m.c(mp,0,bt,0); m.c(bt,1,big,0); m.c(bt,0,big,1)
# posicion actual de la ventana (al abrirla)
upk=m.obj("unpack 0 0 0 0",[400,250,100,22],1,4,["int","int","int","int"])
m.c(pk,0,upk,0); m.c(upk,0,big,4); m.c(upk,1,big,5)
tl=m.obj("t l l l",[1000,500,60,22],1,3,["","",""])
m.c(big,0,tl,0)
# 1) soltar -> deja de arrastrar
eend=m.obj("expr ($i1==0)+($i8*0)",[1200,530,80,22],1,1); send=m.obj("sel 1",[1200,560,40,22],2,2,["bang",""])
z=m.msg("0",[1200,590,30,22])
gt=m.obj("gate",[1000,640,40,22],2,1)
m.c(tl,2,eend,0); m.c(eend,0,send,0); m.c(send,0,z,0); m.c(z,0,gt,0)
# 2) mientras arrastra -> mover
m.c(tl,1,gt,1)
mv=m.obj("t l l l l",[1000,670,80,22],1,4,["","","",""])
m.c(gt,0,mv,0)
nl=m.obj("expr $i5+$i7+($i8*0)",[1000,700,80,22],1,1); nt=m.obj("expr $i6+$i8",[1090,700,80,22],1,1)
nr=m.obj("expr $i5+$i7+"+str(W)+"+($i8*0)",[1180,700,100,22],1,1); nb=m.obj("expr $i6+$i8+"+str(H)+"",[1290,700,100,22],1,1)
pk2=m.obj("pack 0 0 0 0",[1000,740,150,22],4,1)
m.c(mv,3,nb,0); m.c(mv,2,nr,0); m.c(mv,1,nt,0); m.c(mv,0,nl,0)
m.c(nb,0,pk2,3); m.c(nr,0,pk2,2); m.c(nt,0,pk2,1); m.c(nl,0,pk2,0)
m.c(nt,0,big,5); m.c(nl,0,big,4)
wm2=m.msg("window size $1 $2 $3 $4, window exec",[1000,770,220,22])
m.c(pk2,0,wm2,0); m.c(wm2,0,s1,0)
# 3) apretar dentro de la barra superior -> empieza a arrastrar
est=m.obj("expr $i1==1&&$i2==0&&$i3>=$i5&&$i3<=$i5+"+str(W-26)+"&&$i4>=$i6&&$i4<=$i6+24+($i8*0)",[1100,530,330,22],1,1)
ssel=m.obj("sel 1",[1100,560,40,22],2,2,["bang",""]); one=m.msg("1",[1100,590,30,22])
m.c(tl,0,est,0); m.c(est,0,ssel,0); m.c(ssel,0,one,0); m.c(one,0,gt,0)
dp=m.obj("print ClipPopup-drag",[1150,590,120,22],1,0,[]); m.c(ssel,0,dp,0)
# al cerrar, cortar cualquier arrastre
m.c(npoll,0,z,0)
main=m.patcher([50,50,600,500],devicewidth=175.0)
doc={"patcher":main}
js=json.dumps(doc,indent=1)
open(OUT+"/ClipPopup.maxpat","w").write(js)
data=js.encode()+b"\n\x00"
hdr=b"ampf"+struct.pack("<I",4)+b"aaaa"+b"meta"+struct.pack("<I",4)+b"\x00"*4+b"ptch"+struct.pack("<I",len(data))
open(OUT+"/ClipPopup.amxd","wb").write(hdr+data)
print("ok",len(data))
