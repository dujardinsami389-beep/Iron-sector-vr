from pathlib import Path
p=Path("game/main.gd")
s=p.read_text()
def replace(old,new):
    global s
    if s.count(old)!=1: raise RuntimeError("Unexpected source: "+old[:100])
    s=s.replace(old,new,1)
replace("var mech_id := -1","""var mech_id := -1
var mech_anim_time := 0.0
var mech_speed_now := 0.0
var mech_walk_parts: Array[Node3D] = []
var mech_energy_bars: Array[MeshInstance3D] = []
var mech_speed_label: Label3D
var mech_status_label: Label3D
var mech_radar_dot: MeshInstance3D
var mech_types: Array[String] = ["SCOUT X1","TITAN X2"]""")
anchor="func build_mech_garage() -> void:"
replace(anchor,"""func mech_cylinder(parent: Node3D, at: Vector3, radius: float, length: float, mat: Material, rotation_deg: Vector3 = Vector3.ZERO) -> MeshInstance3D:
	var part := MeshInstance3D.new()
	var shape := CylinderMesh.new()
	shape.top_radius = radius
	shape.bottom_radius = radius
	shape.height = length
	shape.radial_segments = 12
	shape.rings = 1
	part.mesh = shape
	part.material_override = mat
	parent.add_child(part)
	part.position = at
	part.rotation_degrees = rotation_deg
	return part

func mech_detailed_hull(hull: Node3D, idx: int) -> void:
	var steel := material(Color("48585d") if idx==0 else Color("626465"),0.38)
	var panels := material(Color("759197") if idx==0 else Color("9c9076"),0.46)
	var black := material(Color("171e22"),0.28)
	var chrome := material(Color("aab6bd"),0.24)
	var stripe := material(Color("dbb14b") if idx==0 else Color("c16b40"),0.35)
	var glow := material(Color("6cf0ec") if idx==0 else Color("ffac56"),0.0,1.3)
	var glass := material(Color("164752"),0.16)
	var width := 1.0 if idx==0 else 1.17
	for side in [-1,1]:
		var x := float(side)*0.49*width
		var leg := Node3D.new()
		hull.add_child(leg)
		leg.position = Vector3(x,1.30,0)
		leg.name = "LegLeft" if side<0 else "LegRight"
		mech_walk_parts.append(leg)
		mech_cylinder(leg,Vector3(0,0,0),0.23,0.42,black,Vector3(0,0,90))
		box(leg,Vector3(0,-0.23,0.10),Vector3(0.39,0.47,0.44),steel)
		mech_cylinder(leg,Vector3(float(side)*0.23,-0.44,-0.07),0.14,0.28,chrome,Vector3(0,0,90))
		var knee := box(leg,Vector3(0,-0.50,-0.20),Vector3(0.44,0.32,0.20),panels)
		knee.rotation_degrees.x = -12
		box(leg,Vector3(0,-0.83,0.07),Vector3(0.37,0.48,0.42),steel)
		mech_cylinder(leg,Vector3(float(side)*0.23,-0.68,0.17),0.055,0.52,chrome,Vector3(-12,0,0))
		box(leg,Vector3(0,-1.15,-0.14),Vector3(0.60,0.24,0.95),black)
		box(leg,Vector3(0,-1.02,-0.40),Vector3(0.56,0.13,0.38),panels)
		for toe in [-0.16,0.16]:
			box(leg,Vector3(toe,-1.10,-0.64),Vector3(0.22,0.17,0.16),steel)
		box(leg,Vector3(0,-0.77,-0.17),Vector3(0.22,0.08,0.025),stripe)
	box(hull,Vector3(0,1.34,0),Vector3(1.17*width,0.24,0.80),black)
	box(hull,Vector3(0,1.89,0.19),Vector3(1.43*width,0.92,0.72),steel)
	var chest := box(hull,Vector3(0,1.94,-0.29),Vector3(1.10*width,0.62,0.38),panels)
	chest.rotation_degrees.x = -12
	var visor := box(hull,Vector3(0,2.13,-0.50),Vector3(0.94*width,0.28,0.10),glass)
	visor.rotation_degrees.x = -12
	box(hull,Vector3(0,2.16,-0.565),Vector3(0.74*width,0.025,0.018),glow)
	box(hull,Vector3(0,2.43,0.05),Vector3(1.48*width,0.17,0.90),steel)
	box(hull,Vector3(0,2.52,0.12),Vector3(0.72,0.12,0.52),panels)
	for side in [-1,1]:
		var x := float(side)*0.96*width
		mech_cylinder(hull,Vector3(x,2.09,0),0.24,0.32,black,Vector3(0,0,90))
		var shoulder := box(hull,Vector3(x,2.13,0),Vector3(0.56,0.43,0.65),panels)
		shoulder.rotation_degrees.z = float(side)*12.0
		box(hull,Vector3(x,1.72,0.02),Vector3(0.35,0.48,0.40),steel)
		mech_cylinder(hull,Vector3(x,1.48,-0.10),0.14,0.40,black,Vector3(0,0,90))
		box(hull,Vector3(x,1.26,-0.22),Vector3(0.43,0.32,0.53),panels)
		box(hull,Vector3(x,1.27,-0.51),Vector3(0.23,0.14,0.09),glow)
		box(hull,Vector3(float(side)*0.48,1.97,0.66),Vector3(0.40,0.72,0.30),black)
		for fin in range(5):
			box(hull,Vector3(float(side)*0.48,1.72+fin*0.10,0.83),Vector3(0.29,0.035,0.04),chrome)
		box(hull,Vector3(float(side)*0.54,2.39,0.20),Vector3(0.22,0.09,0.22),stripe)
	mech_cylinder(hull,Vector3(0.43,2.70,0.40),0.022,0.32,chrome)
	var number := sign3d(hull,Vector3(0,1.76,-0.52),"%02d" % (idx+1),0.0026)
	number.modulate = Color.WHITE

"""+anchor)
start=s.index("\t\tif not add_mech_asset(hull,")
end=s.index('\t\tvar label := sign3d(hull,Vector3(0,2.9,0)',start)
s=s[:start]+"\t\tmech_detailed_hull(hull,i)\n"+s[end:]
replace("\tmech_cockpit.hide()\n\nfunc mech_distance","""	var screen_mat := material(Color("101d24"),0.30)
	var screen_glow := material(Color("65e9ce"),0.0,1.0)
	box(mech_cockpit,Vector3(0,1.02,-0.92),Vector3(0.95,0.31,0.055),screen_mat)
	mech_display.position = Vector3(0,1.10,-0.88)
	mech_display.pixel_size = 0.0016
	mech_speed_label = sign3d(mech_cockpit,Vector3(-0.25,1.02,-0.88),"0 KM/H",0.0014)
	mech_status_label = sign3d(mech_cockpit,Vector3(0.21,1.02,-0.88),"READY",0.0013)
	for i in range(10):
		var segment := box(mech_cockpit,Vector3(-0.36+i*0.08,0.94,-0.88),Vector3(0.065,0.028,0.016),screen_glow)
		mech_energy_bars.append(segment)
	mech_cockpit.hide()

func mech_distance""")
replace('\t\tmech_display.text = "%d%%  %s" % [int(ceil(mech_charge[mech_id])),"RECHARGE" if mech_at_station(rig.global_position) else "ENERGIE"]',"""		mech_display.text = "%s | %d%%" % [mech_types[mech_id],int(ceil(mech_charge[mech_id]))]
		mech_speed_label.text = "%02d KM/H" % int(rig.velocity.length()*3.6)
		mech_status_label.text = "CHARGE" if mech_at_station(rig.global_position) else ("LOW POWER" if mech_charge[mech_id]<20.0 else "READY")
		for n in range(mech_energy_bars.size()):
			mech_energy_bars[n].visible = mech_charge[mech_id] > float(n)*10.0""")
replace('\t\t\tmech_panel_labels[i].text = "MECHA %02d | %d%% | A : MONTER" % [i+1,int(ceil(mech_charge[i]))]', '\t\t\tmech_panel_labels[i].text = "%s | %d%% | A : MONTER" % [mech_types[i],int(ceil(mech_charge[i]))]')
replace("\t\t\t\tmech_charge[i] = maxf(0.0,mech_charge[i]-1.15*delta)","\t\t\t\tmech_charge[i] = maxf(0.0,mech_charge[i]-(1.4 if i==0 else 0.85)*delta)")
replace("\tif mech_id < 0: return 2.15\n\treturn 0.0 if mech_charge[mech_id] <= 0.0 else 3.3","""	if mech_id < 0:
		mech_speed_now = 0.0
		return 2.15
	if mech_charge[mech_id] <= 0.0:
		mech_speed_now = 0.0
		return 0.0
	var max_speed := 4.1 if mech_id==0 else 2.9
	mech_speed_now = move_toward(mech_speed_now,max_speed,delta*3.0)
	return mech_speed_now""")
replace("\tif mech_id >= 0:\n\t\tmechs[mech_id].global_position = rig.global_position\n\t\tmechs[mech_id].rotation.y = rig.rotation.y","""	if mech_id >= 0:
		mechs[mech_id].global_position = rig.global_position
		mechs[mech_id].rotation.y = rig.rotation.y
		mech_anim_time += delta*rig.velocity.length()*1.8
	for i in range(mech_walk_parts.size()):
		var walking := mech_id == int(i/2) and rig.velocity.length()>0.2
		mech_walk_parts[i].rotation.x = lerpf(mech_walk_parts[i].rotation.x,sin(mech_anim_time+float(i%2)*PI)*0.25 if walking else 0.0,minf(1.0,delta*9.0))""")
p.write_text(s)
print("MECH V2: two detailed chassis, articulated legs, instrument panel and differentiated drive")
