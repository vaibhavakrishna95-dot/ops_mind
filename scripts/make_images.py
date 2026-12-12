import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import FancyBboxPatch, FancyArrowPatch
import math

INK="#0B1B2B"; TEAL="#14B8A6"; AMBER="#F59E0B"; SLATE="#334155"; ICE="#E6F4F1"; PURP="#7C3AED"; ROSE="#E11D48"; BLUE="#2563EB"

def box(ax,x,y,w,h,text,fc,tc="white",fs=11,bold=True,ec=None):
    p=FancyBboxPatch((x,y),w,h,boxstyle="round,pad=0.02,rounding_size=0.15",fc=fc,ec=ec or fc,lw=1.5)
    ax.add_patch(p)
    ax.text(x+w/2,y+h/2,text,ha="center",va="center",color=tc,fontsize=fs,fontweight="bold" if bold else "normal",linespacing=1.3)

def arrow(ax,p,q,color=SLATE,style="-|>",rad=0.0,lw=2,ls="-"):
    ax.add_patch(FancyArrowPatch(p,q,arrowstyle=style,mutation_scale=18,color=color,lw=lw,linestyle=ls,connectionstyle=f"arc3,rad={rad}"))

# ---------------- WORKFLOW ----------------
fig,ax=plt.subplots(figsize=(16,8.2),dpi=150)
ax.set_xlim(0,16);ax.set_ylim(0,9.2);ax.axis("off")
fig.patch.set_facecolor("white")

# stage labels
for x,t in [(0.4,"1  COLLECT"),(3.9,"2  PREPARE"),(7.2,"3  DETECT & PREDICT"),(11.0,"4  REASON & ACT")]:
    ax.text(x,7.55,t,fontsize=12,fontweight="bold",color=TEAL)

box(ax,0.4,3.2,2.6,1.8,"Telemetry source\nCPU · latency\nerrors · throughput\n(1 sample / sec)",INK,fs=11)
box(ax,3.9,3.2,2.6,1.8,"Feature prep\nz-score normalise\n8-tick sliding\nwindows",SLATE,fs=11)

box(ax,7.2,5.6,3.0,1.5,"IsolationForest\n(data science)",BLUE,fs=11)
box(ax,7.2,3.35,3.0,1.5,"Autoencoder\nPyTorch (deep learning)",PURP,fs=11)
box(ax,7.2,1.1,3.0,1.5,"Trend forecast\nlinear fit + 95% band",TEAL,fs=11)

box(ax,11.0,5.4,4.4,1.5,"Anomaly fusion\nboth detectors must agree",AMBER,tc=INK,fs=11)
box(ax,11.0,3.3,4.4,1.5,"Reasoning agent\ndiagnose → plan → explain",ROSE,fs=11)
box(ax,11.0,1.1,2.1,1.6,"Auto-\nremediate",INK,fs=11)
box(ax,13.3,1.1,2.1,1.6,"Dashboard\n+ chat",INK,fs=11)

arrow(ax,(3.0,4.1),(3.9,4.1))
arrow(ax,(6.5,4.4),(7.2,6.3),rad=-0.1)
arrow(ax,(6.5,4.1),(7.2,4.1))
arrow(ax,(6.5,3.8),(7.2,1.9),rad=0.1)
arrow(ax,(10.2,6.35),(11.0,6.2))
arrow(ax,(10.2,4.1),(11.0,5.7),rad=-0.15)
arrow(ax,(13.2,5.4),(13.2,4.8))
arrow(ax,(10.2,2.3),(11.0,3.6),rad=0.1,ls="--")
arrow(ax,(12.0,3.3),(12.0,2.7))
arrow(ax,(14.4,3.3),(14.4,2.7))
# feedback loop (routed below the boxes)
ax.plot([12.05,12.05,1.7],[1.1,0.5,0.5],color=AMBER,lw=2.4,ls="--")
arrow(ax,(1.7,0.5),(1.7,3.2),color=AMBER,lw=2.4,ls="--")
ax.text(6.9,0.15,"feedback: remediation clears the incident → telemetry returns to normal",fontsize=11,color=AMBER,fontweight="bold",ha="center")
ax.text(8,8.8,"OpsMind — end-to-end workflow",fontsize=17,fontweight="bold",color=INK,ha="center",va="center")
fig.savefig("../images/workflow.png",bbox_inches="tight",facecolor="white")
plt.close(fig)

# ---------------- MIND MAP ----------------
fig,ax=plt.subplots(figsize=(16,9),dpi=150)
ax.set_xlim(-8,8);ax.set_ylim(-3.3,4.5);ax.axis("off")
branches=[
 ("Operational\nIntelligence",TEAL,150,["Live telemetry stream","KPI dashboard","Incident timeline","Incident injection"]),
 ("Data Science",BLUE,30,["Z-score baseline","IsolationForest","Trend forecast","95% confidence band"]),
 ("Deep Learning",PURP,-30,["PyTorch autoencoder","Sliding windows (8×4)","Reconstruction error","Per-metric blame"]),
 ("Reasoning\nAgent",ROSE,-150,["Perceive → diagnose","Ranked hypotheses","Plan & explain","Auto-remediation"]),
 ("Platform",AMBER,90,["Flask server","REST JSON API","Chart.js UI","Optional Claude LLM chat"]),
]
R1=3.1
for name,col,ang,leaves in branches:
    a=math.radians(ang); bx,by=R1*math.cos(a)*1.15,R1*math.sin(a)*0.95
    ax.add_patch(FancyArrowPatch((0,0),(bx,by),arrowstyle="-",color=col,lw=5,connectionstyle="arc3,rad=0.0"))
    n=len(leaves)
    for i,l in enumerate(leaves):
        off=(i-(n-1)/2)
        side=1 if math.cos(a)>0 else -1
        if abs(math.cos(a))<0.1: # top branch: spread horizontally
            lx,ly=bx+off*3.3*0.62*1.0,by+1.0+(0.35 if i%2 else 0)
            lx=bx+off*2.7
            ly=by+0.95
            ha="center"
        else:
            lx=bx+side*2.3
            ly=by-off*0.62
            ha="left" if side>0 else "right"
        ax.add_patch(FancyArrowPatch((bx,by),(lx-side*0.1 if ha!="center" else lx,ly-(0.2 if ha=="center" else 0)),arrowstyle="-",color=col,lw=1.8,connectionstyle="arc3,rad=0.1"))
        tx=lx+(0.1*side if ha!="center" else 0)
        ax.text(tx,ly,l,fontsize=11.5,color=INK,ha=ha,va="center",
                bbox=dict(boxstyle="round,pad=0.3",fc=col+"22",ec=col,lw=1.2))
    ax.text(bx,by,name,fontsize=13,fontweight="bold",color="white",ha="center",va="center",
            bbox=dict(boxstyle="round,pad=0.5",fc=col,ec=col))
ax.text(0,0,"OpsMind",fontsize=22,fontweight="bold",color="white",ha="center",va="center",
        bbox=dict(boxstyle="circle,pad=0.7",fc=INK,ec=INK))
fig.savefig("../images/mindmap.png",bbox_inches="tight",facecolor="white")
plt.close(fig)
print("ok")
