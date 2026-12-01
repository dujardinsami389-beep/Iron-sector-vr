from pathlib import Path
import re, json
base=Path("game")
p=base/"main.gd"
s=p.read_text()
# Append only: existing inventory IDs, equipped skins and event stocks stay valid.
new_skins=[
    ("Ocean Current","36bce7","102b42","RARE",9),
    ("Jade Rain","72d79c","102a23","RARE",9),
    ("Ice Crystal","c4ebff","182b4b","RARE",9),
    ("Sakura Drift","ef92c7","45233f","RARE",9),
    ("Electric Grid","5f9fff","142044","EPIQUE",5),
    ("Venom Pulse","b7eb63","24351c","EPIQUE",5),
    ("Nebula Bloom","c48eff","251941","EPIQUE",5),
    ("Crimson Dragon","ee575e","411822","EPIQUE",5),
    ("Hologram Shift","68e6dd","162c42","EPIQUE",5),
    ("Obsidian Rift","f18e61","211c29","LEGENDAIRE",3),
    ("Galaxy Core","d1b3ff","101a38","LEGENDAIRE",3),
    ("Royal Eclipse","f7ce7f","30213d","LEGENDAIRE",3),
]
def append_const(name,values,expected):
    global s
    pattern=r'^const '+name+r' := (\[[^\n]*\])$'
    matches=list(re.finditer(pattern,s,re.M))
    assert len(matches)==1,name
    m=matches[0]
    old=json.loads(m.group(1))
    assert len(old)==expected,(name,len(old))
    s=s[:m.start(1)]+json.dumps(old+values,ensure_ascii=True,separators=(",",":"))+s[m.end(1):]
for name,column in [("COS_NAMES",0),("COS_COLORS",1),("COS_RARITY",3),("COS_WEIGHT",4)]:
    append_const(name,[x[column] for x in new_skins],12)
append_const("COS_FLOW_BASE",[x[2] for x in new_skins],4)
# Keep all effects slow and continuous; existing reduced-motion toggle freezes them.
shader=base/"cosmetic_flow.gdshader"
sh=shader.read_text()
old="""    } else {
        float bands = sin(p.x*1.8+p.y*1.4-t*1.7);
        f = smoothstep(0.40,0.97,bands);
    }
    ALBEDO"""
new="""    } else if (pattern == 3) {
        float bands = sin(p.x*1.8+p.y*1.4-t*1.7);
        f = smoothstep(0.40,0.97,bands);
    } else if (pattern == 4) {
        float w = sin(p.y*2.7 + sin(p.x*1.1-t)*1.5 - t);
        f = smoothstep(-0.4,0.9,w)*0.82;
    } else if (pattern == 5) {
        float col = floor(p.x*1.7);
        float rain = fract(p.y*0.8+t*0.42+sin(col*2.41)*0.5);
        f = (1.0-smoothstep(0.12,0.40,abs(fract(p.x*1.7)-0.5)))*smoothstep(0.18,0.87,rain);
    } else if (pattern == 6) {
        vec2 q = abs(fract(p*0.85)-0.5);
        float edge = 1.0-smoothstep(0.025,0.10,abs(q.x+q.y-0.42));
        f = edge*(0.6+0.4*sin(t+p.x-p.y));
    } else if (pattern == 7) {
        vec2 q = fract(vec2(p.x*0.75+t*0.13,p.y*0.8-t*0.16))-0.5;
        q.x += 0.1*sin(p.y+t);
        f = 1.0-smoothstep(0.10,0.32,length(q*vec2(1.0,1.8)));
    } else if (pattern == 8) {
        vec2 q = abs(fract(p*1.1)-0.5);
        float grid = 1.0-smoothstep(0.025,0.075,min(q.x,q.y));
        f = grid*(0.35+0.65*smoothstep(-0.3,0.9,sin(p.x*1.3+p.y-t*1.4)));
    } else if (pattern == 9) {
        float cells = sin(p.x*2.4+sin(p.y+t))*cos(p.y*2.0-t*0.75);
        f = smoothstep(0.2,0.85,cells)* (0.7+0.3*sin(t));
    } else if (pattern == 10) {
        float cloud = sin(p.x*0.9+p.y*1.3+t*0.4)+cos(p.x*1.8-p.y*0.8-t*0.55);
        f = smoothstep(-0.25,1.6,cloud);
    } else if (pattern == 11) {
        float scales = abs(fract(p.x*0.9+floor(p.y)*0.5)-0.5);
        float arch = abs(fract(p.y)-0.20-0.55*scales);
        f = (1.0-smoothstep(0.03,0.12,arch))*(0.4+0.6*smoothstep(-0.5,0.9,sin(p.y-t)));
    } else if (pattern == 12) {
        float sweep = smoothstep(0.15,0.93,sin(p.y*2.4-t*1.3));
        float lines = 1.0-smoothstep(0.07,0.18,abs(fract(p.y*2.0)-0.5));
        f = 0.65*sweep+0.35*lines;
    } else if (pattern == 13) {
        float fault = sin(p.y*1.4+t*0.4)*0.55+sin(p.y*3.1)*0.18;
        float crack = abs(fract((p.x+fault)*0.68)-0.5);
        f = (1.0-smoothstep(0.02,0.13,crack))*(0.55+0.45*sin(t+p.y*0.4));
    } else if (pattern == 14) {
        vec2 q = p-vec2(3.0);
        float r = length(q);
        float spiral = sin(atan(q.y,q.x+0.0001)*3.0+r*3.4-t);
        float stars = 1.0-smoothstep(0.018,0.075,length(fract(p*2.0)-0.5));
        f = max(smoothstep(0.1,0.9,spiral)*exp(-r*0.15),stars*0.7);
    } else {
        vec2 q = fract(p*0.42)-0.5;
        float r = length(q);
        float halo = 1.0-smoothstep(0.025,0.10,abs(r-0.28-0.045*sin(t)));
        f = halo*(0.65+0.35*cos(t+q.x*2.0));
    }
    ALBEDO"""
assert sh.count(old)==1,"shader anchor"
sh=sh.replace(old,new,1)
# Clamp emissive strength to a gentle glow; no additional lights or particles.
sh=sh.replace("EMISSION = accent_color.rgb*f*0.35;","EMISSION = accent_color.rgb*clamp(f,0.0,1.0)*0.25;")
shader.write_text(sh)
p.write_text(s)
print("ANIMATED COLLECTION: 24 skins, 16 animated patterns, stable inventory IDs, event odds preserved")
