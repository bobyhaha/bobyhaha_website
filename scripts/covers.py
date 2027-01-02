"""Rebuild the small, standalone SVG illustrations used by the Books page."""
import cmath
from math import cos, sin, exp, log2, pi, tau
from pathlib import Path
from random import Random

OUT = Path(__file__).resolve().parents[1] / "static/design/covers"
OUT.mkdir(parents=True, exist_ok=True)
cream = "#fff1ce"
rng = Random(41)
parts = []

def start(top, bottom):
    parts.clear()
    parts.append(f'''<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 360 480">
<defs>
<linearGradient id="sky" x2=".18" y2="1">
<stop stop-color="{top}"/><stop offset=".42" stop-color="{top}"/><stop offset="1" stop-color="{bottom}"/>
</linearGradient>
<filter id="grain"><feTurbulence type="fractalNoise" baseFrequency=".68" numOctaves="3" stitchTiles="stitch"/></filter>
</defs>
<path fill="url(#sky)" d="M0 0h360v480H0z"/>''')

def finish(name):
    parts.append('<path filter="url(#grain)" opacity=".09" d="M0 0h360v480H0z"/>\n</svg>')
    (OUT / (name + ".svg")).write_text("\n".join(parts)+"\n")

def path(d, fill="none", stroke="none", width=1, opacity=1):
    parts.append(f'<path d="{d}" fill="{fill}" stroke="{stroke}" stroke-width="{width}" opacity="{opacity}"/>')

def line(points, color, width=1, opacity=1):
    path("M"+" ".join(f"{x:.1f},{y:.1f}" for x,y in points), "none",color,width,opacity)

def dot(x,y,r,color,alpha=1):
    parts.append(f'<circle cx="{x:.1f}" cy="{y:.1f}" r="{r:.1f}" fill="{color}" opacity="{alpha}"/>')

def stars(n=90):
    for _ in range(n):
        dot(rng.randrange(360),rng.randrange(165,480),rng.uniform(.4,1.6),cream,.68)

# Spacetime well
start("#10245c","#2952c7")
stars()
dot(209,303,64,"#ffc068")
dot(209,301,60,"#091c48")
for k in range(28):
    r=14+2.1*k+.38*k*k
    y=464-132*(1-exp(-r/46))
    parts.append(f'<ellipse cx="209" cy="{y:.1f}" rx="{r:.1f}" ry="{.29*r:.1f}" fill="none" stroke="#9ae6ff" stroke-width="1.3"/>')
for k in range(40):
    a=k*tau/40
    line([(209+r*cos(a),464-132*(1-exp(-r/46))+.29*r*sin(a)) for r in range(14,342,8)],"#98d6ff",.95)
finish("relativity")

# A closed string splitting into two, drawn as sections of a worldsheet.
# The two branches of the complex square root give Cassini ovals.
start("#37163f","#a83e65")
stars(56)
for k in range(45):
    level = 2.05 - 1.84*k/44
    for sign in (-1, 1):
        points = []
        for j in range(-64, 65):
            t = pi*j/64
            z = sign * complex(1 + level*cos(t), level*sin(t))**.5
            points.append((188 + 92*z.real, 254 + k*4.4 + 37*z.imag))
        line(points, cream if k%7 == 0 else "#ffab84", 2 if k%7 == 0 else 1.15, .94)
finish("strings")

# Linked torus sections
start("#954027","#bf5a32")
for k in range(54):
    a=tau*k/54
    pts=[]
    for j in range(46):
        b=j*tau/45
        r=119+53*cos(b)
        x,y=r*cos(a),r*sin(a)*.53+53*sin(b)
        pts.append((183+.94*x+.34*y,374-.34*x+.94*y))
    line(pts,cream if k%3 else "#ffb473",1.5)
finish("manifolds")

start("#223948","#357e80")
# Decision tree
nodes=[(183,233)]
for depth in range(5):
    new=[]
    for x,y in nodes:
        for sign in (-1,1):
            dx=sign*92/2**depth
            path(f'M{x} {y}q0 22 {dx/2} 26t{dx/2} 26',"none","#a8d9c2",2)
            new.append((x+dx,y+52))
        dot(x,y,10-depth,cream if x<180 else "#eaa347")
    nodes=new
finish("state")

start("#91302f","#e5693f")
for i in range(31):
    line([(x,270+5*i+56*sin(x/55+i*.08)+21*sin(x/23-i*.1)) for x in range(-5,370,4)],cream if i%6==0 else "#ffbb89",1.8)
finish("analysis")

start("#15385a","#377699")
for i in range(24):
    y=220+i*12
    x=181+90*cos(i*.33)
    line([(x,y),(362-x,y)],cream,2)
    dot(x,y,10,"#ffc359")
    dot(362-x,y,10,"#6cd7ef")
finish("python")

start("#452559","#733775")
for step in [7,11,15]:
    pts=[(183+144*cos(i*tau/32),365+144*sin(i*tau/32)) for i in range(32)]
    for k,p in enumerate(pts):
        line([p,pts[(k+step)%32]],cream if step!=11 else "#ffa088",1,.82)
        dot(*p,3.4,cream)
finish("algebra")

start("#28326e","#584397")
layers=[[(x,383+(j-(n-1)/2)*23) for j in range(n)] for x,n in zip([16,100,194,280,356],[3,6,9,5,2])]
for l,r in zip(layers,layers[1:]):
    for p in l:
        for q in r: line([p,q],"#acb9ff",1.1,.62)
for layer in layers:
    for p in layer: dot(*p,6.5,cream if p[1]<390 else "#ffb374")
finish("frontier")

# A two-tier switch network feeding four groups of accelerators.
start("#112853","#203d81")
spines = [(86+66*i, 226) for i in range(4)]
leaves = [(49+39*i, 313) for i in range(8)]
for i, a in enumerate(spines):
    for j, b in enumerate(leaves):
        line([a,b], "#89bcff", 1.35, .76)
for j, (x,y) in enumerate(leaves):
    for i in range(4):
        X = x + (i-1.5)*9
        line([(x,y),(X,351),(X,383)], "#89bcff", 1.1)
        for k in range(6):
            path(f"M{X-3.5} {385+13*k}h7v10h-7Z", "#80ccea" if j!=5 else "#ffb968", opacity=1-.08*k)
for j in (1,5):
    line([leaves[j], spines[2]], "#ffbd6c", 3)
for x,y in spines+leaves:
    path(f"M{x-14} {y-7}h28v14h-28Z", "#193561", cream, 1.5)
    for dx in (-7,0,7):
        dot(x+dx, y, 1.9, "#ffd391")
finish("ml-systems")

# A superposition of two degenerate Laplacian eigenmodes on a square.
start("#103836","#1b6860")
for row in range(55):
    v = row/54
    pts = []
    for j in range(91):
        u = j/90
        h = sin(3*pi*u)*sin(2*pi*v) - .7*sin(2*pi*u)*sin(3*pi*v)
        pts.append((360*u, 282+195*v-42*h))
    outline = "M" + " ".join(f"{x:.1f},{y:.1f}" for x,y in pts)
    path(outline+"L360 490H0Z","#0e4645")
    path(outline,stroke=cream if row%6==0 else "#7ce3c0",width=1.8 if row%6==0 else 1.1)
finish("functional-analysis-and-pde")

start("#8d3d22","#e18443")
for i in range(24):
    line([(x,459-i*1.9-155/(1+exp(-(x-130-i*5)/26))+9*sin(x/17+i*.25)+5*sin(x/5+i*.13)) for x in range(-5,368,3)],cream,1.4,.91)
finish("training")

start("#173e39","#1d645b")
for c,x,y in [("#ffbc5b",117,325),("#8fe1c5",253,407)]:
    for i in range(145):
        a,b=rng.gauss(0,49),rng.gauss(0,33)
        dot(x+a,max(242,y+b-.34*a),rng.uniform(1.7,5),c)
line([(54,510),(305,214)],cream,2.5)
finish("python-ml")

start("#333355","#4c498c")
for i in range(14):
    for j in range(12):
        if rng.random()<.44: continue
        path(f'M{j*33-12} {230+i*20}h{rng.choice([7,16,26])}',"none",rng.choice([cream,"#90b6ff","#cb85b0"]),7)
finish("leetcode")

start("#74323b","#a94756")
for x,y,r in [(187,365,134),(145,363,90),(264,391,73)]:
    parts.append(f'<circle cx="{x}" cy="{y}" r="{r}" fill="none" stroke="#ffce8e" stroke-width="1.5"/>')
pts=[(57,399),(184,231),(318,397),(57,399)]
line(pts,cream,2.3)
line([(57,399),(252,315),(184,459),(184,231)],cream,1.5)
for p in pts: dot(*p,6,cream)
finish("olympiad")

start("#153757","#295985")
for j in range(24):
    v=168*.93**j
    a=j*.14
    line([(187+v*cos(a+i*pi/2),383+v*sin(a+i*pi/2)) for i in range(5)],cream if j%3 else "#66cdea",2)
finish("putnam")

# Five views of Fuji in different seasons
for level,(sky,haze,peak,sun) in enumerate([
    ("#192850","#93577c","#192647","#ffc68c"),
    ("#1e515c","#62a8a1","#113e48","#f4e9c5"),
    ("#8d3628","#e98e52","#583038","#ffdc86"),
    ("#3f477d","#9897bd","#273461","#fff0cb"),
    ("#195580","#76b0be","#163e5c","#fb875c")],1):
    start(sky,haze)
    sx=70 if level%2 else 275
    dot(sx,286,51,sun)
    left=205 if level%2 else 109
    for k in range(6):
        x=rng.randint(0,290)
        path(f'M{x} {rng.randint(260,359)}h{rng.randrange(30,116)}',"none",cream,2,.45)
    parts.append(f'<g transform="translate({left} 270)">')
    path("M-270 171Q-83 123 -20 0h38Q84 120 270 171Z",peak)
    path("M-20 0h38q19 34 45 60l-31-15 10 20-35-41-8 27-9-20-38 38 13-24-36 22Q-41 36-20 0",cream)
    parts.append('</g>')
    for k in range(7):
        y=380+k*18
        path(f'M0 {y}q80 {-45+10*k} 180 4t180 0V490H0Z',haze if k%2 else peak,opacity=.85)
    for k in range(23):
        x=rng.randint(0,310)
        path(f'M{x} {rng.randint(415,480)}h{rng.randrange(14,72)}',"none",sun,1.4,.6)
    finish(f"jlpt-n{level}")

# A bipolar coordinate grid from the conformal map z = a coth(w/2).
start("#292454", "#5945a3")
for i in range(-14, 15):
    if i == 0:
        line([(180,236),(180,480)],cream,1,.7)
        continue
    t = abs(i)*.11
    center = 83*(exp(t)+exp(-t))/(exp(t)-exp(-t))
    radius = 166/(exp(t)-exp(-t))
    x=180+(center if i>0 else -center)
    parts.append(f'<circle cx="{x:.2f}" cy="360" r="{radius:.2f}" fill="none" stroke="#9dcaff" stroke-width="1.4"/>')
for i in range(1,24):
    a=i*pi/24
    y=360+83*cos(a)/sin(a)
    radius=83/sin(a)
    parts.append(f'<circle cx="180" cy="{y:.2f}" r="{radius:.2f}" fill="none" stroke="{cream}" stroke-width="1.1"/>')
parts.insert(1,'<clipPath id="plane"><circle cx="180" cy="386" r="162"/></clipPath><g clip-path="url(#plane)">')
parts.append('</g>')
for x in (97,263):
    dot(x,360,7,"#ffae55")
finish("cft")

# Random walks meeting a bell curve.
start("#103f50","#026980")
for i in range(28):
    x = 180
    points = [(x,263)]
    for step in range(58):
        x += rng.choice((-7,7))
        points.append((x,266+step*3))
    line(points,"#a7edec",1.1,.57)
for i in range(12):
    line([(x,458+i*3-95*exp(-((x-180)/78)**2)) for x in range(-4,370,5)],cream,1.6)
finish("probability-theory")

# A gradient descent trajectory on the contours of a curved valley.
start("#5a233a","#ab4438")
for i in range(22):
    points=[]
    for j in range(121):
        a=tau*j/120
        x=(16+10*i)*cos(a)
        y=(7+5*i)*sin(a)+.002*x*x-.25*x
        points.append((196+x,341+y))
    line(points,"#ffb784",1.2)
steps=[(49,449),(75,353),(103,408),(127,334),(152,369),(169,336),(181,352),(196,341)]
line(steps,cream,2.3)
for x,y in steps:
    dot(x,y,4,cream)
finish("deep-learning-theory")

# A binary prefix tree under the binary entropy curve.
start("#211848", "#6046aa")
for j in range(16):
    curve = []
    for k in range(121):
        p = k/120
        entropy = -p*log2(p)-(1-p)*log2(1-p) if 0<p<1 else 0
        curve.append((8+356*p, 482-(238-4.6*j)*entropy))
    line(curve, "#c3b5ff", 1.35, .83-j*.035)

def branch_point(depth, index):
    spread = 294
    return (186+spread*((index+.5)/2**depth-.5), 298+39*depth)

for depth in range(1,5):
    for k in range(2**depth):
        parent = branch_point(depth-1,k//2)
        child = branch_point(depth,k)
        line([parent,child],cream,1.7,.92)
for depth in range(5):
    for k in range(2**depth):
        dot(*branch_point(depth,k),5-depth*.5,cream)
code = [branch_point(d,k) for d,k in enumerate([0,1,2,5,11])]
line(code,"#ffbd51",3.7)
for point in code:
    dot(*point,5.4,"#ffbd51")
dot(186,244,5,"#ffbd51")
finish("information-theory")

# Geodesics through ideal points on the Poincaré disk.
start("#073938", "#047667")
cx, cy, radius = 189, 342, 120
dot(cx, cy, radius, "#092c35", .63)

def ideal_point(k):
    angle = k*tau/18 - pi/2
    return (cx+radius*cos(angle), cy+radius*sin(angle))

def geodesic(k, span, color, width, opacity):
    x,y = ideal_point(k)
    u,v = ideal_point(k+span)
    a = span*pi/18
    r = radius*sin(a)/cos(a)
    path(f"M{x:.3f} {y:.3f} A{r:.3f} {r:.3f} 0 0 0 {u:.3f} {v:.3f}",
         "none",color,width,opacity)

for k in range(18):
    for span in (1,2,3,4,6,8):
        geodesic(k,span,"#9cf8db",1.2,.75 if span<4 else .54)
parts.append(f'<circle cx="{cx}" cy="{cy}" r="{radius}" fill="none" stroke="{cream}" stroke-width="1.9"/>')
for k in range(0,18,6):
    geodesic(k,6,"#ffd07c",3.5,1)
    dot(*ideal_point(k),5,"#ffd07c")
finish("riemannian-geometry")

# Successive confidence ellipses around an estimated reward parameter.
start("#48203d", "#ae3c43")
for i in range(23):
    t = i/22
    x, y = 224-67*t*t, 318+51*t*t
    rx, ry = 18+176*t, 10+82*t
    angle = -48+30*t
    parts.append(f'<ellipse cx="{x:.1f}" cy="{y:.1f}" rx="{rx:.1f}" ry="{ry:.1f}" transform="rotate({angle:.1f} {x:.1f} {y:.1f})" fill="none" stroke="#ffc99e" stroke-width="1.4" opacity=".78"/>')
path("M10 461 Q113 278 354 232",stroke=cream,width=2.5)
line([(10,461),(354,232)],"#ffab56",2)
path("M10 461 C38 368 90 357 354 341",stroke=cream,width=2.5)
dot(224,318,6,"#ffcd65")
finish("reinforcement-learning-theory")

# A layered circuit with one highlighted path from input to output.
start("#083c45", "#127969")
widths = [12,10,8,6,4,2,1]
def gate(row, k):
    return (188+(k-(widths[row]-1)/2)*25, 451-row*37)

for row, n in enumerate(widths[1:],1):
    for k in range(n):
        for j in range(widths[row-1]-n+1):
            line([gate(row-1,k+j),gate(row,k)],"#a5f5e4",1.6,.73)
route = [gate(i,j) for i,j in enumerate([2,2,0,0,0,0,0])]
line(route,"#ffc267",3.4)
for row, n in enumerate(widths):
    for k in range(n):
        point = gate(row,k)
        dot(*point,6,"#083c45")
        dot(*point,4.7 if point in route else 3.6,"#ffc267" if point in route else cream)
finish("computational-complexity")

# A Wilson loop enclosing a patch of a tilted lattice.
start("#102352", "#205ab2")
def lattice(i,j):
    return (188+23*(i-j), 383+10*i+13*j)

for k in range(-6,7):
    for edge in [(lattice(k,-7),lattice(k,7)),(lattice(-7,k),lattice(7,k))]:
        line(edge,"#8dd9ff",1.25,.8)
    for m in range(-6,7):
        dot(*lattice(k,m),2.2,"#b8e7ff")
loop=[lattice(i,j) for i,j in [(-3,-2),(3,-2),(3,2),(-3,2)]]
path("M"+" ".join(f"{x},{y}" for x,y in loop)+"Z",fill="#ffcc75",opacity=.23)
line(loop+[loop[0]],"#ffcf6d",4.2)
for point in loop:
    dot(*point,5.5,cream)
finish("gauge-theory")

# The Paley graph on 17 vertices, with one triangle picked out.
start("#3a2458", "#805192")
vertices = [(188+111*sin(k*tau/17),348-111*cos(k*tau/17)) for k in range(17)]
squares = {k*k%17 for k in range(1,17)}
for i, p in enumerate(vertices):
    for j in range(i):
        if (i-j)%17 in squares:
            line([p,vertices[j]],"#f0cbff",1.35,.74)
triangle = [vertices[i] for i in (0,4,8)]
line(triangle+[triangle[0]],"#ffc766",3.4)
for p in vertices:
    dot(*p,5.5,"#ffc766" if p in triangle else cream)
finish("graph-theory")

# Trefoil in a knot diagram. Draw the overcrossings last.
start("#23194c", "#754395")
def trefoil(t):
    return (187+40*(sin(t)+2*sin(2*t)), 334-40*(cos(t)-2*cos(2*t)))

for i in (1, 3, 5, 0, 2, 4):
    strand = [trefoil((i+k/80)*pi/3) for k in range(81)]
    for weight, color in [(37,"#40205e"),(30,"#ffe6ab"),(26,"#ba6281"),
                          (22,"#ffd58b"),(17,"#ad416a"),(13,"#ffad76"),
                          (8,"#ab3d60"),(4,cream)]:
        line(strand,color,weight)
finish("tqft")

# Stereographic projection of a family of Hopf fibres on a Clifford torus.
start("#073946", "#117c85")
for k in range(28):
    points = []
    for j in range(97):
        u, v = tau*j/96, tau*(j/96+k/28)
        x, y, z = .8*cos(u), .8*sin(u), .6*cos(v)
        scale = 69/(1-.6*sin(v))
        points.append((186+scale*x,346+scale*(.79*y+.6131*z)))
    line(points, "#ffcb67" if k%7==0 else "#adf9ed", 3 if k%7==0 else 1.3, .9)
finish("algebraic-topology")

# Ising spin domains on a periodic square lattice near criticality.
start("#592138", "#ab4231")
spin_rng = Random(179)
n = 52
spins = [spin_rng.choice([-1,1]) for _ in range(n*n)]
for _ in range(85*n*n):
    i = spin_rng.randrange(n*n)
    row, col = divmod(i,n)
    neighbors = (spins[(i+n)%(n*n)] + spins[i-n] +
                 spins[row*n+(col+1)%n] + spins[row*n+(col-1)%n])
    if spin_rng.random() < exp(-.88137*spins[i]*neighbors):
        spins[i] *= -1
for row in range(36):
    for col in range(n):
        color = "#ffda80" if spins[row*n+col]>0 else "#70233a"
        dot(2+col*7,237+row*7,3.05,color,min(1,(row+1)/5))
finish("statistical-physics")

# Processor package, fan-out traces and a floorplan of the die.
start("#12234a", "#295ea4")
parts.append('<g transform="translate(24 37) scale(.87)">')
for side in range(4):
    parts.append(f'<g transform="rotate({90*side} 185 351)">')
    for pin in range(-7,8):
        x = 185+pin*9
        end = x+pin*8
        y = 241-abs(pin)*3
        color = "#ffbd67" if pin%4==0 else "#8fdcff"
        line([(x,277),(x,267),(end,267-abs(pin)*8),(end,min(y,262-abs(pin)*8))],color,1.65)
        dot(end,min(y,262-abs(pin)*8),3.5,color)
        line([(x,269),(x,285)],cream,4)
    parts.append('</g>')
path("M111 277h148v148H111Z","#0a2451","#9fddff",2)
path("M122 288h126v126H122Z","#225b92",cream,1.5)
for y in [295,352]:
    for x in [129,186]:
        path(f"M{x} {y}h54v54h-54Z", "#143968","#77d8fc",1.3)
        for j in range(6):
            line([(x+5,y+6+4*j),(x+29,y+6+4*j)],"#9bdaff",1.8)
        path(f"M{x+34} {y+5}h15v44h-15Z","#f1a452")
        path(f"M{x+5} {y+32}h24v17h-24Z","#59bada")
parts.append('</g>')
finish("from-bits-to-processors")

# A staircase of standard monomials in three variables.
start("#3d2928", "#aa6639")
def project(x,y,z):
    return (187+21*(x-y),339+10*(x+y)-22*z)

for depth in range(13):
    for x in range(7):
        y = depth-x
        if not 0 <= y < 7:
            continue
        for z in range(max(0,6-(x+2*y)//3)):
            for face, shade in [("x","#a73f2b"),("y","#ec9851"),("z","#ffdb8e")]:
                corners = []
                for a,b in [(0,0),(1,0),(1,1),(0,1)]:
                    offsets = {"x":(1,a,b),"y":(a,1,b),"z":(a,b,1)}
                    dx,dy,dz = offsets[face]
                    corners.append(project(x+dx,y+dy,z+dz))
                path("M"+" ".join(f"{u},{v}" for u,v in corners)+"Z",shade,"#693024",1.25)
finish("commutative-algebra")

# Global AdS cylinder. Geodesics meet the boundary of the disk orthogonally.
start("#081c41", "#105b90")
def disk(x, y, height=0):
    return (186+121*x, 339+46*y+height)

def rim(height, a, b):
    return [disk(cos(t), sin(t), height) for t in (a+(b-a)*i/100 for i in range(101))]

for side in [-1, 1]:
    for i in range(13):
        line(rim(12*i-72,0,side*pi), "#91dcff", 1, .45)
    for i in range(21):
        x,y = cos(i*pi/20), side*sin(i*pi/20)
        line([disk(x,y,-72),disk(x,y,72)], "#91dcff", 1, .58)
    if side == -1:
        parts.append('<ellipse cx="186" cy="339" rx="121" ry="46" fill="#113e6d"/>')
        for i in range(20):
            t = i*pi/20
            line([disk(cos(t),sin(t)),disk(-cos(t),-sin(t))],"#8bdcfc",1,.5)
        for r in [.3,.55,.73,.85,.93,.98]:
            parts.append(f'<ellipse cx="186" cy="339" rx="{121*r}" ry="{46*r}" fill="none" stroke="#b0ecff" opacity=".75"/>')
for h in [-72,0,72]:
    line(rim(h,0,tau),cream,1.8)
for i in range(16):
    a = tau*i/16
    dot(*disk(cos(a),sin(a),-72),2.8,cream)
angles = [.28+.15*k for k in range(7)]
for k, angle in enumerate(angles):
    radius = sin(angle)/cos(angle)
    arc = [disk(radius*sin(t), radius*cos(t)-1/cos(angle))
           for t in ((pi/2-angle)*i/40 for i in range(-40,41))]
    line(arc,"#ffbc54" if k==6 else "#ffe0a0",4 if k==6 else 1.7)
line(rim(0,-pi/2-angles[-1],-pi/2+angles[-1]),"#ffbc54",4)
for p in [arc[0], arc[-1]]:
    dot(*p,5.6,cream)
finish("ads-cft")

# A smooth activation and its quantized approximation over a dot grid.
start("#153543", "#10796e")
for row in range(11):
    for col in range(15):
        dot(34+22*col,228+22*row,2,"#9ee8da",.55)
def activation(x):
    return 448-220/(1+exp(-(x-188)/32))

samples = []
for col in range(15):
    x = 34+22*col
    y = 228+22*round((activation(x)-228)/22)
    samples.extend([(x-11,y),(x+11,y)])
    line([(x,448),(x,y)],"#9ee8da",8,.24)
line(samples,"#ffc753",4)
line([(x,activation(x)) for x in range(23,354,3)],cream,2.5)
for x,y in samples[1:-1:2]:
    dot(x,y,4.2,"#ffc753")

finish("tinyml")

# Parallel strands fork into 16 lanes and rejoin at a synchronization point.
start("#30204c", "#804272")
for direction in [-1,1]:
    for level in range(4):
        n = 2**level
        x = 185+direction*(155-level*33)
        for i in range(n):
            y = 344+244*((i+.5)/n-.5)
            for sign in [-1,1]:
                y2 = y+sign*61/n
                path(f"M{x} {y} h{direction*-8} l{direction*-18} {y2-y} h{direction*-7}",
                     stroke="#ffcb77" if i==0 and sign==-1 else "#edbeed",width=2.5)
            dot(x,y,4.8,cream)
for i in range(16):
    y = 344+244*((i+.5)/16-.5)
    line([(162,y),(208,y)],"#ffcb77" if i==0 else "#edbeed",2.5)
    for x in [162,208]:
        dot(x,y,3.6,cream)
    dot(170+30*((i*7)%16)/15,y,4,"#ffbc69")
finish("fast-code")

# Two-loop vacuum diagram above a fluctuating field.
start("#13264a", "#255db0")
for row in range(20):
    points = []
    for x in range(-5,371,3):
        y = 376+row*6+16*sin(x/34+row*.32)+8*cos(x/17-row*.43)
        points.append((x,y))
    line(points,"#81c6ff",1.4,.85)
for r in (70,76,82):
    parts.append(f'<circle cx="187" cy="302" r="{r}" fill="none" stroke="{cream}" stroke-width="{2.5 if r==76 else 1}" opacity=".87"/>')
for x, y, direction in [(187,226,1),(187,378,-1)]:
    path(f"M{x+direction*12} {y}l{-direction*22} -9v18Z",cream)
line([(111+152*i/192,302+11*sin(tau*i/24)) for i in range(193)],"#ffbe56",3.4)
for x in [111,263]:
    dot(x,302,7,"#ffbe56")
    dot(x,302,3,cream)
finish("quantum-field-theory")

# The family (t², t³ − at) on the book's title page, from a cusp to nodal cubics.
start("#432043", "#a74062")
for i in range(17):
    a = i / 10
    points = []
    for j in range(-175,176):
        t = j/100
        x, y = 51+133*t*t, 345+122*t*(t*t-a)
        if 219 <= y <= 471:
            points.append((x,y))
    line(points,cream if i == 12 else "#ffb78f",3.8 if i == 12 else 1.6,.95)
    if i%4 == 0:
        dot(51+133*a,345,4.8 if i == 12 else 3.2,cream)
finish("algebraic-geometry")

# Brownian motion with a pair of square-root envelopes.
start("#104442", "#09776c")
walks = Random(581)
for sign in (-1, 1):
    line([(25+2*i,345+sign*8*i**.5) for i in range(171)], "#94e4ce", 1.4, .8)
for n in range(29):
    pts = [(25, 345)]
    for i in range(1, 171):
        pts.append((25+2*i, pts[-1][1] + walks.gauss(0, 3.9)))
    line(pts, "#ffbc65" if n==28 else (cream if n%3 else "#71eddb"),
         3.7 if n==28 else 1.25, 1 if n==28 else .56)
dot(25,345,5.5,cream)
finish("probability-and-stochastic-calculus")

# Hofstadter butterfly. Count eigenvalues below each energy by the
# signs of the pivots in the tridiagonal Harper Hamiltonian.
start("#261939", "#542553")
for i in range(91):
    potential = [2*cos(tau*i*j/180) for j in range(120)]
    prev = 0
    bands = [[], []]
    for k in range(137):
        energy = -4 + 8*k/136
        count, pivot = 0, 1e20
        for h in potential:
            pivot = h-energy-1/(pivot if abs(pivot)>1e-10 else 1e-10)
            count += pivot < 0
        if count > prev:
            for x in {2*i,360-2*i}:
                bands[int(count-prev>1)].append(f"M{x-1.1:.1f} {353-28*energy:.1f}h2.2")
        prev = count
    for band, color in zip(bands, ["#b29acf", "#ffb07c"]):
        if band:
            path("".join(band),stroke=color,width=1.9)
finish("fields-of-quantum-matter")

# Gaussian primes in a disk, with circles of equal norm.
start("#11293e", "#17596b")
cx, cy, unit = 186, 339, 7.85
for r in (5, 9, 13, 17):
    parts.append(f'<circle cx="{cx}" cy="{cy}" r="{r*unit:.2f}" fill="none" stroke="#7adacd" opacity=".4"/>')
line([(cx,191),(cx,487)],"#a7efe3",1,.5)
line([(32,cy),(340,cy)],"#a7efe3",1,.5)

def prime(n):
    return n > 1 and all(n % d for d in range(2, int(n**.5)+1))

for a in range(-17,18):
    for b in range(-17,18):
        norm = a*a+b*b
        if norm > 289:
            continue
        if a and b:
            if not prime(norm):
                continue
        elif abs(a+b)%4 != 3 or not prime(abs(a+b)):
            continue
        accent = norm in (13,41,89,149,229) or a*b == 0
        dot(cx+a*unit,cy+b*unit,3.8 if accent else 2.3,"#ffb558" if accent else cream)
finish("algebraic-number-theory")

# A geometric graph and its minimum spanning tree, computed by Kruskal's algorithm.
start("#4b183d", "#aa3943")
layout = Random(594)
points = [(14+37*i+layout.uniform(-11,11),225+39*j+layout.uniform(-14,14))
          for j in range(7) for i in range(10)]
edges = sorted(((x-X)**2+(y-Y)**2,i,j) for i,(x,y) in enumerate(points)
               for j,(X,Y) in enumerate(points[:i]))
for length2,i,j in edges:
    if length2 < 68**2:
        line([points[i],points[j]],"#ffbab7",1.15,.44)
parent = list(range(len(points)))

def root(i):
    while parent[i] != i:
        i = parent[i]
    return i

for _,i,j in edges:
    a,b = root(i),root(j)
    if a != b:
        parent[a] = b
        line([points[i],points[j]],"#ffbf65",3.1)
for x,y in points:
    dot(x,y,4.7,"#58203a")
    dot(x,y,3.1,cream)
finish("advanced-algorithms")

# A projection of a high-dimensional sample with principal axes and nested ellipses.
start("#171945", "#3545a1")
sample = Random(530)
def project(u,v):
    return 189+u*.86+v*.51, 344-u*.51+v*.86
for i in range(1150):
    u,v=sample.gauss(0,96),sample.gauss(0,39)
    x,y=project(u,v)
    if y>186:
        dot(x,y,sample.uniform(.65,2.45),"#ffd080" if abs(v)>48 else "#91e5fe",sample.uniform(.4,.96))
for k in range(1,7):
    line([project(28*k*cos(t*tau/150),11.5*k*sin(t*tau/150)) for t in range(151)],cream,1.15,.72)
for u,v in ((215,0),(0,109)):
    line([project(-u,-v),project(u,v)],"#ffbd62",2)
    dot(*project(u,v),4.3,cream)
finish("high-dimensional-statistics")

# Layerwise transformation of a grid into curved feature coordinates.
start("#123c3b","#00675d")
def layer(k,u,v):
    a=k/4
    return (58+66*k+34*u+11*v+11*a*sin(v*3+u),
            372-15*k+66*v-20*u+43*a*sin(3*u+v*1.8))
for j in range(9):
    for i in range(9):
        points=[layer(k,i/4-1,j/4-1) for k in range(5)]
        line(points,"#8bf5cf",.7,.23)
for k in range(5):
    for i in range(9):
        p=i/4-1
        for points in ([layer(k,p,j/24-1) for j in range(49)],
                       [layer(k,j/24-1,p) for j in range(49)]):
            line(points,"#89e6c5" if k%2==0 else "#ffcd93",1.2,.88)
        for j in range(9):
            dot(*layer(k,p,j/4-1),1.8,"#ffc373" if p>0 else cream)
finish("mathematics-of-deep-learning")

# A trefoil with the crossing order determined by the height of its centerline.
start("#4d2049","#922950")
def knot(t):
    return (186+50*(sin(t)+2*sin(2*t)),332+45*(cos(t)-2*cos(2*t)),-sin(3*t))
for i in sorted(range(600), key=lambda i:knot(i*tau/600)[2]):
    t=i*tau/600
    x,y,z=knot(t)
    X,Y,_=knot(t+.001)
    dx,dy=X-x,Y-y
    length=(dx*dx+dy*dy)**.5
    def edge(d):
        return x+d*dy/length,y-d*dx/length
    line([edge(-19),edge(19)],"#360e35",3.5)
    line([edge(-16),edge(16)],"#ffac77",3.2,.77+.22*z)
    if i%3==0:
        line([edge(-16),edge(16)],"#672344",1,.8)
    for d in (-16,-8,0,8,16):
        dot(*edge(d),1.25 if abs(d)==16 else .88,cream)
finish("differential-topology")

# A scheduler timeline with migrations between cores.
start("#14253e","#1a415a")
jobs=Random(558)
palette=["#ffa466","#5ecfc3","#ef7162","#9cbcff","#ffda7a"]
previous={}
for row in range(10):
    y=220+25*row
    x=-jobs.randrange(50)
    while x<360:
        job=jobs.randrange(5)
        width=jobs.choice([14,24,34,54,74])
        parts.append(f'<rect x="{x}" y="{y}" width="{width}" height="14" rx="2" fill="{palette[job]}"/>')
        if job in previous and previous[job][1] < y:
            u,v=previous[job]
            path(f"M{u},{v+14} C{u},{v+27} {x+6},{y-13} {x+6},{y}",stroke=cream,width=1.3,opacity=.75)
            dot(x+6,y,2.2,cream)
        previous[job]=x+width-6,y
        x+=width+jobs.choice([3,3,9])
finish("operating-systems")

# A spacetime diagram of eight processes exchanging messages.
start("#451d22","#a8402b")
for i in range(8):
    x=44+40*i
    line([(x,200),(x,490)],"#ffc4a9",1.2,.6)
    dot(x,200,3.4,cream)
for i,j,t,delay in [(2,0,213,31),(2,1,219,40),(2,4,225,27),(2,5,234,43),(2,7,240,30),
                    (0,2,266,26),(1,2,278,23),(4,2,277,32),(7,2,287,39),(5,2,295,21),
                    (2,6,344,34),(2,3,350,28),(2,0,356,25),(2,1,365,38),(2,7,370,33),
                    (0,2,405,34),(3,2,396,27),(6,2,413,31),(7,2,425,44),(1,2,423,29)]:
    p,q=(44+i*40,t),(44+j*40,t+delay)
    ink="#ffd179" if i==2 else "#a0e6df"
    line([p,q],ink,2)
    dot(*p,3.3,cream)
    dot(*q,5.3,ink)
    dot(*q,2,"#6b2420")
finish("distributed-systems")

# A zigzagging gradient descent trajectory on a tilted quadratic.
start("#1f2f52","#325987")
def quadratic(x,y):
    return 185+0.94*x-.34*y,347+.34*x+.94*y
for i in range(1,32):
    line([quadratic(12*i*cos(t*tau/180),4.5*i*sin(t*tau/180)) for t in range(181)],"#91e4db",1.15,.72)
steps=[quadratic(-166*.84**i,(-1)**i*79*.87**i) for i in range(23)]
line(steps,"#ffac62",2.7)
for i,p in enumerate(steps):
    dot(*p,max(2.4,5-i*.16),cream)
dot(185,347,5,"#ffc462")
finish("convex-optimization")

# The lower envelope of a family of lines, as used by the convex hull trick.
start("#2c1d52","#6a3390")
def tangent(k,x):
    # Tangent to a downward parabola at u, in drawing coordinates.
    u=24+24*k
    return 262+.0062*(u-180)**2+.0124*(u-180)*(x-u)
for k in range(14):
    line([(x,tangent(k,x)) for x in range(-5,366) if tangent(k,x)>190],"#c9a4ff",1.3,.72)
envelope=[(x,max(tangent(k,x) for k in range(14))) for x in range(-4,365)]
path("M-4,490 "+" ".join(f"L{x},{y:.1f}" for x,y in envelope)+" L364,490Z","#ffb45f",opacity=.2)
line(envelope,"#ffbf6b",3.4)
for k in range(13):
    x=36+24*k
    dot(x,tangent(k,x),4,cream)
finish("contest-algorithms")

# A syntax tree lowered to rows of machine code bytes.
start("#0f3442","#14606b")
code=Random(693)
tree={"":(180,205)}
inks=["#ffb35c","#7fe0d0","#ff8d72","#b3c7ff"]
for depth in range(4):
    for name in [n for n in tree if len(n)==depth]:
        x,y=tree[name]
        for bit,sign in (("0",-1),("1",1)):
            child=name+bit
            tree[child]=(x+sign*84/2**depth,y+36)
            X,Y=tree[child]
            ink=inks[int(child[:2],2)] if depth else cream
            line([(x,y),(X,Y)],ink,2,.9)
for name,(x,y) in tree.items():
    dot(x,y,8-1.2*len(name),inks[int(name[:2],2)] if len(name)>1 else cream)
    if len(name)==4:
        ink=inks[int(name[:2],2)]
        line([(x,y),(x,374)],ink,1.2,.6)
        for row in range(8):
            if code.random()<.82:
                parts.append(f'<rect x="{x-8:.1f}" y="{374+13*row}" width="16" height="9" rx="1.5" fill="{ink}" opacity="{code.uniform(.4,1):.2f}"/>')
finish("compilers")

# A B+ tree with a highlighted search path and linked leaves.
start("#3f1f2b","#94402f")
def page(x,y,keys,hit=None,cell=12):
    left=x-keys*cell/2
    for i in range(keys):
        fill="#ffc466" if i==hit else "#ffd9c0"
        parts.append(f'<rect x="{left+i*cell:.1f}" y="{y}" width="{cell-1.5}" height="19" rx="1.5" fill="{fill}" opacity="{1 if i==hit else .8}"/>')
levels=[(212,[180]),(292,[66,180,294]),(382,[28+38*i for i in range(9)])]
for (y,upper),(Y,lower) in zip(levels,levels[1:]):
    for i,x in enumerate(upper):
        for j in range(3):
            X=lower[3*i+j]
            chosen=(Y==292 and j==2) or (Y==382 and i==2 and j==0)
            u=x+(j-1)*(14 if y==212 else 12)
            path(f"M{u} {y+19}C{u} {y+52} {X} {Y-34} {X} {Y}",stroke="#ffc466" if chosen else "#ffb99a",width=3 if chosen else 1.3,opacity=1 if chosen else .75)
page(180,212,4,3,14)
for i,x in enumerate(levels[1][1]):
    page(x,292,3,0 if i==2 else None)
for i,x in enumerate(levels[2][1]):
    for row in range(4):
        page(x,382+22*row,3,1 if i==6 and row==2 else None,10)
    if i<8:
        line([(x+14,391),(x+24,391)],cream,1.8)
finish("databases")

# Additive increase and multiplicative decrease: four flows approach a fair share.
start("#0d2b4e","#17608a")
rates=[92.,46.,14.,3.]
history=[]
for step in range(181):
    history.append(rates[:])
    if sum(rates)>=190:
        rates=[r/2 for r in rates]
    else:
        rates=[r+1.55 for r in rates]
bottom=[480.]*181
for flow,ink in enumerate(["#ffb45c","#ff8267","#6fd8d0","#a9c8ff"]):
    top=[b-h[flow] for b,h in zip(bottom,history)]
    d="M"+" L".join(f"{2*i},{y:.1f}" for i,y in enumerate(top))
    d+=" L"+" L".join(f"{2*i},{bottom[i]:.1f}" for i in reversed(range(181)))+"Z"
    path(d,ink,opacity=.88)
    line([(2*i,y) for i,y in enumerate(top)],cream,1.5)
    bottom=top
path("M0 284H360",stroke=cream,width=1.6,opacity=.85)
for i in range(15):
    for j in range(4):
        dot(12+24*i,272-13*j,1.8,cream,.75-.16*j)
finish("computer-networks")

# A Galton board; the bins hold the outcome of a simulated run.
start("#0f3b35","#1c7058")
board=Random(519)
for row in range(12):
    for i in range(row+1):
        dot(180+24*(i-row/2),204+13*row,2.7,cream,.9)
bins=[0]*13
for _ in range(210):
    bins[sum(board.random()<.5 for _ in range(12))]+=1
for i,n in enumerate(bins):
    x=180+24*(i-6)
    for k in range(n):
        dot(x-7+7*(k%3),476-7*(k//3),3.1,"#ffbd62" if abs(i-6)<2 else "#8fe3c0")
for i in range(14):
    line([(180+24*(i-6.5),362),(180+24*(i-6.5),480)],"#b9efd8",1,.6)
x=180
trail=[(180,190)]
for row in range(12):
    x+=board.choice((-12,12))
    trail.append((x,210+13*row))
line(trail,"#ff9a6b",2.6)
dot(*trail[-1],5,"#ff9a6b")
finish("quant-interviews")

# A commit graph: branches leave the main line and are merged back.
start("#1b1f3b","#39407e")
commits=Random(232)
lanes=[60,120,180,240,300]
inks=[cream,"#ffb45c","#74dbc6","#ff8a7a","#a9b9ff"]
line([(60,190),(60,490)],cream,3)
for lane,first,last in [(1,1,5),(2,2,9),(3,4,7),(4,5,11),(1,7,12),(3,9,13)]:
    x,y,Y=lanes[lane],204+21*first,204+21*last
    path(f"M60 {y}C60 {y+17} {x} {y+4} {x} {y+21}V{Y-21}C{x} {Y-4} 60 {Y-17} 60 {Y}",stroke=inks[lane],width=2.6)
    for row in range(first+1,last):
        if row in (first+1,last-1) or commits.random()<.7:
            dot(x,204+21*row,5.4,inks[lane])
            dot(x,204+21*row,2.2,"#262b55")
for row in range(14):
    dot(60,204+21*row,6.2,cream)
    dot(60,204+21*row,2.6,"#262b55")
finish("missing-semester")

# Edge-on accretion disk with the far side lensed above and below the shadow.
start("#0b1635", "#3b2348")
stars(140)
parts.append('''<defs>
<radialGradient id="halo"><stop offset=".45" stop-color="#ffa462" stop-opacity=".75"/><stop offset=".58" stop-color="#f26545" stop-opacity=".36"/><stop offset="1" stop-color="#ef5e45" stop-opacity="0"/></radialGradient>
<linearGradient id="disk"><stop stop-color="#fc6941"/><stop offset=".27" stop-color="#fff2b5"/><stop offset=".63" stop-color="#ffad6b"/><stop offset="1" stop-color="#cf423d"/></linearGradient>
</defs><g transform="translate(184,339) rotate(-12)">''')
dot(0,0,163,"url(#halo)")
dot(0,0,83,"#060b20")
for i in range(4):
    parts.append(f'<circle r="{76+i*1.3}" fill="none" stroke="#ffb36d" stroke-width="{1.5 if i==0 else .75}" opacity="{1-i*.18}"/>')
dust=Random(557)
for side in [-1,1]:
    for i in range(58):
        a=i/57
        r=78+51*a
        height=(78+52*a) if side<0 else (78+14*a)
        pts=[]
        for j in range(-104,105):
            x=2*j
            y=side*(height*exp(-(abs(x)/r)**2.5)+a*13)
            pts.append((x,y))
        line(pts,"url(#disk)",dust.uniform(.45,1.45),(.92-.68*a) if side<0 else .52-.42*a)
for j in range(42):
    k=j/41
    line([(x,(-15+36*k)*(1-.45*(x/210)**2)+.7*sin(x/54+3*k)) for x in range(-212,213,5)],
         "url(#disk)",1.1,.92-.77*abs(k*2-1))
parts.append('</g>')
finish("black-holes-and-quantum-gravity")

# Hexagonal weight diagram of an SU(3) representation. The multiplicity
# increases by one with each step away from the boundary.
start("#112f41","#0a5655")
radius=6
def weight(a,b):
    return (183+22*(a+.5*b),346+22*(3**.5/2)*b)
def shell(a,b):
    return max(abs(a),abs(b),abs(a+b))
for k in range(1,radius+1):
    pts=[weight(a*k,b*k) for a,b in [(1,0),(0,1),(-1,1),(-1,0),(0,-1),(1,-1),(1,0)]]
    line(pts,"#80dfcd",1.4,.88)
weights=[(a,b) for a in range(-radius,radius+1) for b in range(-radius,radius+1) if shell(a,b)<=radius]
for a,b in weights:
    for da,db in [(1,0),(0,1),(-1,1)]:
        if shell(a+da,b+db)<=radius:
            line([weight(a,b),weight(a+da,b+db)],"#a9f7df",1,.48)
for a,b in weights:
    level=radius-shell(a,b)
    x,y=weight(a,b)
    dot(x,y,3.9+.95*level,"#103846")
    dot(x,y,2.6+.94*level,["#79dbc8",cream,"#8ae4da","#ffbc66",cream,"#ff9468","#ffcf65"][level])
    if level>=2:
        dot(x,y,1.1+.54*level,"#114456")
finish("representation-theory")

# Slice of the Fermat quintic, z1**5 + z2**5 = 1. Rotate the five
# branches of each root, then project the four real coordinates in pairs.
start("#20183e", "#47256c")
stars(64)
def quintic(u, v, a, b):
    z = complex(u, v)
    p = cmath.cos(z)**.4 * cmath.exp(1j*tau*a/5)
    q = cmath.sin(z)**.4 * cmath.exp(1j*tau*b/5)
    return (185 + 87*(p.real - .40*q.imag), 333 + 75*(q.real + .45*p.imag))

for a in range(5):
    for b in range(5):
        ink = ["#8ac9ff", "#f7b4da", "#b6a3ff", "#ffce8d", "#83ece5"][(a+2*b)%5]
        for j in range(13):
            u = pi*j/24
            points = [quintic(u, k/18, a, b) for k in range(-21,22)]
            line(points, ink, 1.4 if j in (0,12) else .75, .84 if j in (0,12) else .46)
        for j in (-1,0,1):
            line([quintic(pi*k/48, j*21/18, a, b) for k in range(25)], cream, .9, .74)
finish("complex-geometry-and-hodge-theory")

# Spatial prisoner's dilemma. One defector in a sea of cooperators.
# The colors distinguish persistent strategies from switches on the last turn.
start("#072f3b", "#02595c")
radius = 40
cells = [(x,y) for x in range(-radius,radius+1) for y in range(-radius,radius+1)]
neighbors = {p: [(p[0]+i,p[1]+j) for i in (-1,0,1) for j in (-1,0,1)] for p in cells}
coop = {p: p != (0,0) for p in cells}
for turn in range(114):
    score = {p: (10 if coop[p] else 19)*sum(coop.get(q,True) for q in neighbors[p]) for p in cells}
    before = coop
    coop = {p: before[max(neighbors[p],key=lambda q: score.get(q,0))] for p in cells}
colors = {(True,True):"#1a917e",(False,False):"#103243",
          (False,True):"#ff935b",(True,False):"#ffd072"}
for change, ink in colors.items():
    tiles = [f"M{182+5*x},{342+5*y}h4.7v4.7h-4.7z" for x,y in cells
             if abs(y)<=27 and abs(x)<=37 and (before[x,y],coop[x,y]) == change]
    path("".join(tiles), ink)
finish("game-theory-and-mechanism-design")

# Mirror symmetry. Two families of torus fibers meet on a central axis.
start("#101937", "#33204c")
stars(80)
line([(185,192),(185,463)],cream,.85,.52)
for side,ink,edge in [(-1,"#55e3df","#b9f4ff"),(1,"#ff7d86","#ffcf8d")]:
    for j in range(35):
        t = j/34
        a = t*pi
        x = 185 + side*(78 + 17*cos(a))
        y = 324 + 58*cos(a)
        rx,ry = 70+18*sin(a), 34+19*sin(a)
        angle = side*(.53 + .91*t)
        points = []
        for k in range(81):
            u = tau*k/80
            v,w = rx*cos(u),ry*sin(u)
            points.append((x+v*cos(angle)-w*sin(angle), y+v*sin(angle)+w*cos(angle)))
        line(points, edge if j%6==0 or j==34 else ink, 1.65 if j%6==0 else 1.05,.91)
for y in (211,324,444):
    dot(185,y,6,cream,.18)
    dot(185,y,2.8,cream)
finish("mirror-symmetry")

# Scattering amplitudes. Project a cyclic polytope on a trigonometric moment curve.
start("#36132d", "#8c303d")
vertices = []
for i in range(17):
    a = tau*i/17 - .24
    vertices.append((184+119*cos(a)+39*cos(2*a+1), 339+94*sin(a)+30*sin(2*a+.3)))
for i,p in enumerate(vertices):
    q = vertices[(i+1)%len(vertices)]
    r = vertices[(i+7)%len(vertices)]
    path(f"M{p[0]:.1f} {p[1]:.1f}L{q[0]:.1f} {q[1]:.1f}L{r[0]:.1f} {r[1]:.1f}Z",
         ("#ffac47","#fa566c","#fc713e")[i%3],opacity=.6)
    for j in range(i):
        line([p,vertices[j]],cream,.75,.43)
for i,p in enumerate(vertices):
    line([p,vertices[(i+6)%17]],"#ffcf78",1.6)
    line([p,vertices[(i+1)%17]],cream,1.4)
    dot(*p,3.4,cream)
finish("scattering-amplitudes-and-the-amplituhedron")

# Quantum chaos. Geodesics of the Poincare disk connect successive
# iterates of the angle doubling map on its boundary.
start("#002f35", "#064f59")
cx,cy,r = 186,331,125
dot(cx,cy,r,"#032032")

def geodesic(a, ink, width, opacity):
    b = 2*a + .57
    da = (b-a+pi)%tau-pi
    radius = r*abs(sin(da/2)/cos(da/2))
    x,y = cx+r*cos(a),cy+r*sin(a)
    u,v = cx+r*cos(b),cy+r*sin(b)
    path(f"M{x:.2f} {y:.2f}A{radius:.2f} {radius:.2f} 0 0 {int(da<0)} {u:.2f} {v:.2f}",
         stroke=ink,width=width,opacity=opacity)
    return x,y

for i in range(256):
    pt = geodesic(tau*i/256,"#71ffda" if i%4 else "#ffdb90",.85,.57)
    if i%4==0:
        dot(*pt,1.65,cream)
for i in range(14):
    pt = geodesic(.033*2**i-.57,"#ffb44f",2.2,1)
    dot(*pt,3.2,cream)
finish("quantum-chaos-and-holography")

# Quantum information. Reflect a regular right-angled pentagon in its
# geodesic edges to build a tensor network on the Poincare disk.
start("#10234b", "#143a70")
cx,cy,r = 186,350,113
dot(cx,cy,r+2,"#071a30")
radius = (cos(pi/5+pi/4)/cos(pi/5-pi/4))**.5
pentagon = [radius*cmath.exp(1j*(tau*k/5-pi/2)) for k in range(5)]

def disk(z):
    return cx+r*z.real,cy+r*z.imag

def arc_center(a,b):
    return -1j*((1+abs(a)**2)*b-(1+abs(b)**2)*a)/(2*(a.conjugate()*b).imag)

def reflect(z,c):
    return c+(abs(c)**2-1)/(z-c).conjugate()

pending = [(0j,pentagon,0)]
seen = set()
for z,vertices,depth in pending:
    key = (round(z.real,6),round(z.imag,6))
    if key in seen:
        continue
    seen.add(key)
    for a,b in zip(vertices,vertices[1:]+vertices[:1]):
        c = arc_center(a,b)
        neighbor = reflect(z,c)
        if abs(neighbor) < .966 and depth<5:
            pending.append((neighbor,[reflect(v,c) for v in vertices],depth+1))
        mid = (z+neighbor)/2
        line([disk(z),disk(mid)],"#62dfe6",max(.75,1.9-.22*depth),.95)
    dot(*disk(z),max(1.25,5-depth),cream if depth%2 else "#ffa95b")
for i in range(120):
    dot(*disk(cmath.exp(1j*tau*i/120)),1.4,cream)
finish("quantum-information-and-spacetime")

# Integrability. Three strands cross in the order of a Yang-Baxter braid.
start("#482020","#952b22")
colors = ["#ffba41","#66dfcd","#ffe9b3"]
lanes = [0,1,2]
for col, left in enumerate([0,1,0]):
    x = 18+112*col
    new = lanes.copy()
    new[left],new[left+1] = lanes[left+1],lanes[left]
    straight = 2 if left==0 else 0
    for j in [left+1,straight,left]:
        y = 271+77*j
        v = 271+77*new.index(lanes[j])
        def strand(h):
            return f"M{x} {y+h}C{x+54} {y+h} {x+58} {v+h} {x+112} {v+h}"
        path(strand(0),stroke="#64201c",width=39)
        for h in range(-15,16,4):
            path(strand(h),stroke=colors[lanes[j]],width=2.15,opacity=.98)
    lanes = new
for j in range(3):
    for x,color in [(18,colors[j]),(354,colors[lanes[j]])]:
        dot(x,271+77*j,5,color)
finish("integrability-and-the-bethe-ansatz")

# Geometric Langlands. Two sheets of a spectral curve meet at branch points.
start("#301845","#4c276b")
def spectral(x,y,sheet):
    z = complex(x,y)
    w = sheet*cmath.sqrt(z-1)*cmath.sqrt(z+1)
    return (187+72*x+18*y,350+36*y-8*x-44*w.real)
for sheet,ink in [(1,"#ffb8a0"),(-1,"#bdaaff")]:
    for j in range(-16,17):
        y = .05*j
        line([spectral(i/20,y,sheet) for i in range(-38,39)],ink,1,.83)
    for i in range(-38,39,2):
        x = i/20
        for side in [-1,1]:
            line([spectral(x,side*j*.05,sheet) for j in range(17)],ink,.75,.75)
for x in [-1,1]:
    dot(*spectral(x,0,1),9,cream,.3)
    dot(*spectral(x,0,1),4,cream)
finish("geometric-langlands-and-gauge-theory")
