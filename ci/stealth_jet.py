from pathlib import Path
p=Path("game/main.gd")
s=p.read_text()
def replace(old,new):
    global s
    if s.count(old)!=1: raise RuntimeError("Jet anchor: "+repr(old[:100]))
    s=s.replace(old,new,1)
start=s.index("func build_flight_vehicle() -> void:")
end=s.index("\nfunc flight_enter() -> void:",start)
s=s[:start]+'''# Original stylized aircraft geometry for the 07 concept.
func jet_loft(parent: Node3D, at: Vector3, sections: Array, mat: Material, half: bool = false) -> MeshInstance3D:
	var surface := SurfaceTool.new()
	surface.begin(Mesh.PRIMITIVE_TRIANGLES)
	surface.set_smooth_group(-1)
	var points: Array[Vector3] = []
	var n := 12
	for section in sections:
		var z: float = section[0]
		var w: float = section[1]
		var h: float = section[2]
		var cy: float = section[3]
		for i in range(n):
			var angle := (PI if half else TAU)*float(i)/float(n-1 if half else n)
			points.append(Vector3(cos(angle)*w,cy+sin(angle)*h,z))
	var edges := n-1 if half else n
	for r in range(sections.size()-1):
		for i in range(edges):
			var a := r*n+i
			var b := r*n+(i+1)%n
			for k in [a,b,a+n,b,b+n,a+n]: surface.add_vertex(points[k])
	if not half:
		var last := (sections.size()-1)*n
		for i in range(1,n-1):
			for k in [0,i+1,i,last,last+i,last+i+1]: surface.add_vertex(points[k])
	surface.generate_normals()
	var node := MeshInstance3D.new()
	node.mesh = surface.commit()
	node.material_override = mat
	parent.add_child(node)
	node.position = at
	return node

func jet_slab(parent: Node3D, outline: Array[Vector2], at: Vector3, thickness: float, mat: Material) -> MeshInstance3D:
	var surface := SurfaceTool.new()
	surface.begin(Mesh.PRIMITIVE_TRIANGLES)
	surface.set_smooth_group(-1)
	var v: Array[Vector3] = []
	for side in [-1,1]:
		for point in outline: v.append(Vector3(point.x,float(side)*thickness*0.5,point.y))
	var n := outline.size()
	for i in range(1,n-1):
		for k in [0,i,i+1,n,n+i+1,n+i]: surface.add_vertex(v[k])
	for i in range(n):
		var j := (i+1)%n
		for k in [i,j,i+n,j,j+n,i+n]: surface.add_vertex(v[k])
	surface.generate_normals()
	var node := MeshInstance3D.new()
	node.mesh = surface.commit()
	node.material_override = mat
	parent.add_child(node)
	node.position = at
	return node

func jet_line(parent: Node3D, a: Vector3, b: Vector3, width: float, mat: Material) -> MeshInstance3D:
	var node := box(parent,(a+b)*0.5,Vector3(width,a.distance_to(b),width),mat)
	node.quaternion = Quaternion(Vector3.UP,(b-a).normalized())
	return node

func build_flight_vehicle() -> void:
	var shell := material(Color("abb8c6"),0.62)
	shell.roughness = 0.32
	shell.cull_mode = BaseMaterial3D.CULL_DISABLED
	var dark := material(Color("263541"),0.58)
	dark.roughness = 0.42
	dark.cull_mode = BaseMaterial3D.CULL_DISABLED
	var trim := material(Color("566b7a"),0.58)
	trim.cull_mode = BaseMaterial3D.CULL_DISABLED
	var rubber := material(Color("14191f"),0.05)
	var gold := material(Color("b29767"),0.65)
	var glow := material(Color("54e5ff"),0.0,1.25)
	var window := glass_mech_material()
	window.albedo_color = Color(0.20,0.44,0.55,0.27)
	flight_model = Node3D.new()
	flight_model.name = "GenesisJet07"
	add_child(flight_model)
	flight_model.position = AIR_PARK
	# Long tapered nose and sculpted body, no cylindrical propeller.
	jet_loft(flight_model,Vector3(0,1.14,0),[[-4.55,0.025,0.03,-0.05],[-3.9,0.35,0.22,0.0],[-2.8,0.65,0.39,0.0],[-1.45,0.86,0.53,0.0],[0.2,1.03,0.53,0.0],[1.8,1.05,0.45,0.0],[3.3,0.90,0.34,0.0],[3.8,0.72,0.28,0.0]],shell)
	jet_loft(flight_model,Vector3(0,1.14,0),[[-4.56,0.02,0.03,-0.05],[-3.9,0.354,0.224,0.0],[-3.0,0.59,0.36,0.0]],dark)
	var canopy := jet_loft(flight_model,Vector3.ZERO,[[-2.65,0.10,0.02,1.55],[-2.10,0.49,0.40,1.53],[-1.25,0.63,0.66,1.54],[-0.35,0.56,0.60,1.52],[0.34,0.27,0.20,1.55],[0.55,0.03,0.01,1.54]],window,true)
	canopy.name = "JetPanoramicCanopy"
	canopy.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	armor_plate(flight_model,Vector3(0,1.72,-0.82),Vector3(0.40,0.61,0.16),rubber,Vector3(-12,0,0))
	box(flight_model,Vector3(0,1.52,-1.15),Vector3(0.41,0.13,0.50),rubber)
	armor_plate(flight_model,Vector3(0,1.63,-2.14),Vector3(0.74,0.20,0.42),dark)
	box(flight_model,Vector3(0,1.75,-2.12),Vector3(0.34,0.025,0.15),glow)
	for side in [-1,1]:
		var d := float(side)
		var wing_points: Array[Vector2] = [Vector2(d*0.78,-1.55),Vector2(d*5.05,0.65),Vector2(d*4.82,1.45),Vector2(d*2.35,1.78),Vector2(d*0.80,2.4)]
		jet_slab(flight_model,wing_points,Vector3(0,1.08,0),0.20,shell)
		var flap_points: Array[Vector2] = [Vector2(d*2.35,1.78),Vector2(d*4.82,1.45),Vector2(d*4.67,1.82),Vector2(d*2.30,2.15)]
		jet_slab(flight_model,flap_points,Vector3(0,1.08,0),0.13,dark)
		jet_line(flight_model,Vector3(d*4.95,1.12,0.68),Vector3(d*4.77,1.12,1.42),0.045,glow)
		jet_line(flight_model,Vector3(d*1.12,1.18,-1.38),Vector3(d*4.75,1.18,0.62),0.018,trim)
		armor_plate(flight_model,Vector3(d*1.11,1.15,-0.72),Vector3(0.82,0.66,2.5),dark,Vector3(0,d*5,0))
		armor_plate(flight_model,Vector3(d*1.18,1.15,-1.73),Vector3(0.69,0.49,0.14),rubber)
		jet_line(flight_model,Vector3(d*0.93,0.96,-1.81),Vector3(d*0.93,1.32,-1.81),0.032,glow)
		jet_line(flight_model,Vector3(d*1.43,0.96,-1.81),Vector3(d*1.43,1.32,-1.81),0.032,glow)
		for j in range(4): box(flight_model,Vector3(d*1.17,1.00+float(j)*0.10,-1.82),Vector3(0.35,0.035,0.035),trim)
		jet_loft(flight_model,Vector3(d*0.79,1.16,0),[[0.6,0.54,0.42,0.0],[2.5,0.52,0.39,0.0],[3.75,0.44,0.36,0.0]],shell)
		mech_cylinder(flight_model,Vector3(d*0.79,1.16,3.83),0.38,0.35,dark,Vector3(90,0,0))
		mech_cylinder(flight_model,Vector3(d*0.79,1.16,4.02),0.29,0.04,glow,Vector3(90,0,0))
		var tail: Array[Vector2] = [Vector2(0,-0.85),Vector2(1.48,0.10),Vector2(1.38,0.77),Vector2(0,1.12)]
		var stab := jet_slab(flight_model,tail,Vector3(d*0.9,1.16,2.61),0.13,trim)
		if side<0: stab.scale.x = -1.0
		var fin := jet_slab(flight_model,[Vector2(0,-0.85),Vector2(1.68,0.02),Vector2(1.65,0.63),Vector2(0,1.10)],Vector3(d*0.87,1.47,2.57),0.13,dark)
		fin.rotation_degrees.z = d*68.0
		jet_line(flight_model,Vector3(d*0.51,1.58,-2.04),Vector3(d*0.60,1.66,-0.45),0.032,glow)
		for j in range(5): box(flight_model,Vector3(d*(0.78+float(j)*0.16),1.25,0.55),Vector3(0.09,0.014,0.32),trim)
	# Landing gear, decorative metallic detail and removable-looking panels.
	for pos in [Vector3(0,0,-2.6),Vector3(-1.28,0,1.40),Vector3(1.28,0,1.40)]:
		mech_cylinder(flight_model,pos+Vector3(0,0.62,0),0.065,0.83,gold)
		mech_cylinder(flight_model,pos+Vector3(0,0.28,0),0.28,0.19,rubber,Vector3(0,0,90))
		mech_cylinder(flight_model,pos+Vector3(0.105,0.28,0),0.13,0.025,trim,Vector3(0,0,90))
	var number := sign3d(flight_model,Vector3(-0.49,1.49,-2.85),"07",0.0030)
	number.rotation_degrees = Vector3(-35,-65,0)
	number.modulate = Color("17212a")
	flight_propeller = Node3D.new()
	flight_propeller.name = "JetEngineVisual"
	flight_model.add_child(flight_propeller)
	flight_cockpit = Node3D.new()
	flight_cockpit.name = "Jet07Cockpit"
	rig.add_child(flight_cockpit)
	for side in [-1,1]:
		var d := float(side)
		armor_plate(flight_cockpit,Vector3(d*0.67,1.12,0),Vector3(0.18,0.48,1.66),trim)
		jet_line(flight_cockpit,Vector3(d*0.69,1.30,0.63),Vector3(d*0.69,1.32,-0.78),0.024,glow)
		jet_line(flight_cockpit,Vector3(d*0.67,1.30,-0.77),Vector3(d*0.42,2.08,-0.69),0.058,shell)
		jet_line(flight_cockpit,Vector3(d*0.42,2.08,-0.69),Vector3(d*0.51,2.08,0.57),0.045,trim)
		var panel := armor_plate(flight_cockpit,Vector3(d*0.43,1.18,-0.62),Vector3(0.39,0.20,0.14),dark,Vector3(-15,d*13,0))
		for j in range(3): box(flight_cockpit,Vector3(d*0.43-0.09+float(j)*0.09,1.19,-0.53),Vector3(0.04,0.04,0.018),glow)
	armor_plate(flight_cockpit,Vector3(0,1.03,-0.82),Vector3(1.26,0.36,0.24),dark)
	box(flight_cockpit,Vector3(0,1.10,-0.69),Vector3(0.82,0.20,0.025),material(Color("07141c")))
	flight_display = sign3d(flight_cockpit,Vector3(0,1.10,-0.67),"JET 07 | 0 KM/H",0.00155)
	flight_display.modulate = Color("6cf0ff")
	var cockpit_window := jet_loft(flight_cockpit,Vector3.ZERO,[[-1.20,0.25,0.15,1.30],[-0.85,0.67,0.70,1.36],[-0.20,0.73,0.87,1.36],[0.60,0.69,0.72,1.36]],window,true)
	cockpit_window.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	cockpit_window.name = "JetCockpitGlass"
	flight_cockpit.hide()
''' +s[end:]
replace("flight_propeller.rotation.z += dt*flight_speed*2.0","flight_propeller.rotation.z = 0.0")
# Keep arcade flight speed and limits; no real weapons or weapons system is introduced.
replace('flight_status = "AVION | %d km/h | ALT %d m"','flight_status = "JET 07 | %d km/h | ALT %d m"')
p.write_text(s)
test=Path("game/check_startup.gd")
t=test.read_text()
anchor='\tprint("STARTUP TEST OK: world, player, network, locker and starter inventory")'
assert t.count(anchor)==1
t=t.replace(anchor,'''	var jet = world.get("flight_model")
	if jet.name!="GenesisJet07" or jet.find_children("JetPanoramicCanopy","MeshInstance3D",true,false).size()!=1:
		push_error("JET TEST: exterior or canopy missing")
		quit(1)
		return
	if world.get("flight_cockpit").find_children("JetCockpitGlass","MeshInstance3D",true,false).size()!=1:
		push_error("JET TEST: cockpit window missing")
		quit(1)
		return
	print("JET TEST OK: 07 aircraft, swept wings, twin tail and panoramic glass")
'''+anchor,1)
test.write_text(t)
print("JET 07: original faceted fuselage, swept wings, twin tail, cyan engine visuals, canopy and digital cockpit")
