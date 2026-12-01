from pathlib import Path
import re, json, colorsys
base=Path("game")
p=base/"main.gd"
s=p.read_text()
# Stable IDs 0..23 are preserved. 14 animated families x 6 distinct editions.
families=[
 ("Inferno",0),("Tidal",4),("Aurora",1),("Circuit",2),
 ("Prism",3),("Rainfall",5),("Crystal",6),("Petal",7),
 ("Volt",8),("Bio Pulse",9),("Nebula",10),("Dragon",11),
 ("Spectral",12),("Singularity",14)
]
# Edition, hue, saturation, rarity, draw weight, speed, UV scale, angle.
editions=[
 ("Azure",0.57,0.70,"RARE",9,0.65,0.86,0.0),
 ("Jade",0.39,0.73,"RARE",9,0.75,1.15,0.35),
 ("Crimson",0.99,0.80,"RARE",9,0.85,1.0,-0.45),
 ("Amethyst",0.76,0.68,"EPIQUE",5,0.90,1.35,0.70),
 ("Glacier",0.52,0.30,"EPIQUE",5,0.60,1.65,-0.75),
 ("Royal Gold",0.11,0.68,"LEGENDAIRE",3,0.72,1.20,1.15)
]
def rgbhex(h,s,v):
    return "".join(f"{round(c*255):02x}" for c in colorsys.hsv_to_rgb(h%1,s,v))
new=[]
for family_index,(family,pattern) in enumerate(families):
    for edition,h,sat,rarity,weight,speed,scale,angle in editions:
        hue=(h+(family_index%4-1.5)*0.012)%1
        new.append(dict(name=f"{family} {edition}",color=rgbhex(hue,sat,0.96),
            base=rgbhex(hue,sat*0.68,0.17),rarity=rarity,weight=weight,pattern=pattern,
            speed=round(speed*(0.94+0.02*(family_index%7)),3),
            scale=round(scale*(0.95+0.05*(family_index%3)),3),angle=angle))
assert len(new)==84
def read_const(name):
    m=re.search(r'^const '+name+r' := (\[[^\n]*\])$',s,re.M)
    assert m,name
    return json.loads(m.group(1))
def set_const(name,values):
    global s
    pattern=r'^const '+name+r' := \[[^\n]*\]$'
    s,n=re.subn(pattern,lambda m:"const "+name+" := "+json.dumps(values,separators=(",",":")),s,flags=re.M)
    assert n==1,name
for name,key,count in [("COS_NAMES","name",24),("COS_COLORS","color",24),("COS_RARITY","rarity",24),("COS_WEIGHT","weight",24),("COS_FLOW_BASE","base",16)]:
    old=read_const(name)
    assert len(old)==count
    set_const(name,old+[x[key] for x in new])
assert len(set(read_const("COS_NAMES")))==108
for name in ["COS_NAMES","COS_COLORS","COS_RARITY","COS_WEIGHT"]:
    assert len(read_const(name))==108
assert len(read_const("COS_FLOW_BASE"))==100
profiles={
 "COS_FLOW_PATTERNS":list(range(16))+[x["pattern"] for x in new],
 "COS_FLOW_SPEEDS":[1.0]*16+[x["speed"] for x in new],
 "COS_FLOW_SCALES":[1.0]*16+[x["scale"] for x in new],
 "COS_FLOW_ANGLES":[0.0]*16+[x["angle"] for x in new],
}
anchor='func cos_configure_flow(fx: ShaderMaterial, id: int) -> void:'
assert s.count(anchor)==1
s=s.replace(anchor,"\n".join("const "+k+" := "+json.dumps(v,separators=(",",":")) for k,v in profiles.items())+"\n\n"+anchor,1)
old='\tfx.set_shader_parameter("pattern",id-8)'
assert s.count(old)==1
s=s.replace(old,'''	var index := id-8
	fx.set_shader_parameter("pattern",COS_FLOW_PATTERNS[index])
	fx.set_shader_parameter("flow_speed",COS_FLOW_SPEEDS[index])
	fx.set_shader_parameter("flow_scale",COS_FLOW_SCALES[index])
	fx.set_shader_parameter("flow_angle",COS_FLOW_ANGLES[index])''',1)
# Jump ten entries with the right stick. Existing left stick and event controls stay unchanged.
anchor="\tif nav.length()>0.6:"
assert s.count(anchor)==1
s=s.replace(anchor,'''	var fast_nav := right.get_vector2(&"primary").y if xr_mode else 0.0
	if absf(fast_nav)>0.65:
		if not cos_nav_held:
			cos_selected = posmod(cos_selected+(-10 if fast_nav>0 else 10),COS_NAMES.size()+5)
		cos_nav_held = true
	elif nav.length()>0.6:''',1)
s=s.replace("Joystick haut/bas : objet | gauche/droite : cible","Stick G : objet/cible | Stick D : saut de 10")
shader=base/"cosmetic_flow.gdshader"
sh=shader.read_text()
anchor="uniform bool animated = true;"
assert sh.count(anchor)==1
sh=sh.replace(anchor,anchor+"""
uniform float flow_speed = 1.0;
uniform float flow_scale = 1.0;
uniform float flow_angle = 0.0;
""",1)
old="    float t = animated ? TIME * 0.65 : 0.0;\n    vec2 p = UV * 6.0;"
assert sh.count(old)==1
sh=sh.replace(old,"""    float t = animated ? TIME * 0.65 * flow_speed : 0.0;
    vec2 q0 = (UV - vec2(0.5)) * 6.0 * flow_scale;
    float c = cos(flow_angle);
    float sn = sin(flow_angle);
    vec2 p = vec2(c*q0.x-sn*q0.y,sn*q0.x+c*q0.y)+vec2(3.0);""",1)
shader.write_text(sh)
p.write_text(s)
# Catalog is source-side documentation, no external models required.
(base/"cosmetic_catalog.json").write_text(json.dumps({"total":108,"animated":100,"new_editions":new},indent=2))
print("COSMETIC CATALOG: 108 skins total, 100 animated; 84 new procedural editions, 16 underlying motion patterns")
