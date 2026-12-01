from pathlib import Path
p=Path("game/main.gd")
s=p.read_text()
def replace(old,new):
    global s
    if s.count(old)!=1: raise RuntimeError("Glass mech anchor: "+repr(old[:100]))
    s=s.replace(old,new,1)
start=s.index("func mech_detailed_hull(hull: Node3D, idx: int) -> void:")
end=s.index("func build_mech_garage() -> void:",start)
s=s[:start]+'''# Original hard-surface geometry inspired by the generated cockpit concept.
func armor_plate(parent: Node3D, at: Vector3, dimensions: Vector3, mat: Material, rotation_deg: Vector3 = Vector3.ZERO) -> MeshInstance3D:
	var mesh := SurfaceTool.new()
	mesh.begin(Mesh.PRIMITIVE_TRIANGLES)
	var corners: Array[Vector2] = [Vector2(-0.5,-0.34),Vector2(-0.34,-0.5),Vector2(0.34,-0.5),Vector2(0.5,-0.34),Vector2(0.5,0.34),Vector2(0.34,0.5),Vector2(-0.34,0.5),Vector2(-0.5,0.34)]
	var verts: Array[Vector3] = []
	for ring in range(4):
		var radius := 0.84 if ring==0 or ring==3 else 1.0
		var z: float = [-0.5,-0.34,0.34,0.5][ring]
		for v in corners:
			verts.append(Vector3(v.x*radius*dimensions.x,v.y*radius*dimensions.y,z*dimensions.z))
	mesh.set_smooth_group(-1)
	for ring in range(3):
		for i in range(8):
			var a := ring*8+i
			var b := ring*8+(i+1)%8
			for n in [a,a+8,b,b,a+8,b+8]: mesh.add_vertex(verts[n])
	for i in range(1,7):
		for n in [0,i,i+1,24,24+i+1,24+i]: mesh.add_vertex(verts[n])
	mesh.generate_normals()
	var node := MeshInstance3D.new()
	node.mesh = mesh.commit()
	node.material_override = mat
	parent.add_child(node)
	node.position = at
	node.rotation_degrees = rotation_deg
	return node

func glass_mech_material() -> StandardMaterial3D:
	var m := StandardMaterial3D.new()
	m.albedo_color = Color(0.35,0.67,0.78,0.21)
	m.transparency = BaseMaterial3D.TRANSPARENCY_ALPHA
	m.cull_mode = BaseMaterial3D.CULL_DISABLED
	m.metallic = 0.12
	m.roughness = 0.15
	return m

func mech_canopy(parent: Node3D, center: Vector3, width: float, height: float, depth: float, glass: Material, metal: Material, glow: Material) -> Node3D:
	var canopy := Node3D.new()
	canopy.name = "FacetedGlassCanopy"
	parent.add_child(canopy)
	canopy.position = center
	var front: Array[Vector3] = [Vector3(-0.36,-0.50,-0.64),Vector3(-0.50,-0.21,-0.56),Vector3(-0.46,0.29,-0.48),Vector3(-0.30,0.50,-0.27),Vector3(0.30,0.50,-0.27),Vector3(0.46,0.29,-0.48),Vector3(0.50,-0.21,-0.56),Vector3(0.36,-0.50,-0.64)]
	var rim: Array[Vector3] = []
	for v in front: rim.append(Vector3(v.x*width,v.y*height,v.z*depth))
	var middle := Vector3(0,0,-0.70*depth)
	var surface := SurfaceTool.new()
	surface.begin(Mesh.PRIMITIVE_TRIANGLES)
	surface.set_smooth_group(-1)
	for i in range(8):
		var a := rim[i]
		var b := rim[(i+1)%8]
		surface.add_vertex(middle)
		surface.add_vertex(a)
		surface.add_vertex(b)
		var bar := box(canopy,(a+b)*0.5,Vector3(0.046, a.distance_to(b),0.055),metal)
		bar.quaternion = Quaternion(Vector3.UP,(b-a).normalized())
		if i in [0,2,4,6]:
			var lamp := box(canopy,a.lerp(b,0.5)+Vector3(0,0,-0.027),Vector3(0.022,a.distance_to(b)*0.70,0.018),glow)
			lamp.quaternion = bar.quaternion
	surface.generate_normals()
	var screen := MeshInstance3D.new()
	screen.name = "TransparentWindshield"
	screen.mesh = surface.commit()
	screen.material_override = glass
	screen.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	canopy.add_child(screen)
	return canopy

func mech_detailed_hull(hull: Node3D, idx: int) -> void:
	var steel := material(Color("d3d5d6"),0.48)
	steel.roughness = 0.42
	var panels := material(Color("edf0ee"),0.40)
	panels.roughness = 0.42
	cos_mech_materials.append(panels)
	var black := material(Color("20272c"),0.38)
	var chrome := material(Color("a2adb6"),0.65)
	var gold := material(Color("b88a39"),0.72)
	var stripe := material(Color("e5a32c"),0.24)
	var glow := material(Color("65e9ff"),0.0,1.3)
	var glass := glass_mech_material()
	var width := 1.0 if idx==0 else 1.17
	for side in [-1,1]:
		var d := float(side)
		var leg := Node3D.new()
		hull.add_child(leg)
		leg.name = "LegLeft" if side<0 else "LegRight"
		leg.position = Vector3(d*0.49*width,1.30,0)
		mech_walk_parts.append(leg)
		mech_cylinder(leg,Vector3.ZERO,0.24,0.48,black,Vector3(0,0,90))
		mech_cylinder(leg,Vector3(d*0.15,-0.21,0.11),0.062,0.40,gold)
		armor_plate(leg,Vector3(0,-0.22,-0.07),Vector3(0.48,0.48,0.49),panels,Vector3(-8,0,d*5))
		armor_plate(leg,Vector3(d*0.16,-0.27,0.14),Vector3(0.22,0.41,0.33),steel)
		mech_cylinder(leg,Vector3(0,-0.50,0),0.19,0.48,black,Vector3(0,0,90))
		mech_cylinder(leg,Vector3(d*0.25,-0.50,0),0.105,0.035,gold,Vector3(0,0,90))
		armor_plate(leg,Vector3(0,-0.51,-0.24),Vector3(0.37,0.28,0.18),panels,Vector3(-12,0,0))
		mech_cylinder(leg,Vector3(d*0.22,-0.78,0.08),0.065,0.43,gold,Vector3(-8,0,0))
		armor_plate(leg,Vector3(0,-0.83,-0.07),Vector3(0.47,0.48,0.47),panels,Vector3(5,0,0))
		for j in range(3):
			var line := box(leg,Vector3(-0.105+float(j)*0.08,-0.79,-0.314),Vector3(0.04,0.13,0.012),stripe)
			line.rotation_degrees.z = -25
		mech_cylinder(leg,Vector3(0,-1.04,0.04),0.13,0.40,black,Vector3(0,0,90))
		armor_plate(leg,Vector3(0,-1.15,-0.19),Vector3(0.62,0.25,0.91),steel)
		armor_plate(leg,Vector3(0,-1.08,-0.44),Vector3(0.47,0.19,0.34),panels)
		box(leg,Vector3(0,-1.12,-0.65),Vector3(0.26,0.022,0.014),glow)
	armor_plate(hull,Vector3(0,1.35,0.06),Vector3(1.13*width,0.32,0.85),black)
	armor_plate(hull,Vector3(0,1.53,-0.22),Vector3(0.72*width,0.33,0.35),panels)
	# Torso is a hollow-looking cabin rather than an opaque chest block.
	armor_plate(hull,Vector3(0,1.99,0.32),Vector3(1.4*width,0.91,0.36),steel)
	armor_plate(hull,Vector3(0,1.66,-0.14),Vector3(1.36*width,0.20,0.72),panels)
	armor_plate(hull,Vector3(0,2.48,0.04),Vector3(1.46*width,0.20,0.84),panels)
	for side in [-1,1]:
		var d := float(side)
		armor_plate(hull,Vector3(d*0.62*width,2.04,0.06),Vector3(0.19,0.76,0.74),steel,Vector3(0,0,d*9))
		armor_plate(hull,Vector3(d*0.51*width,2.43,0.23),Vector3(0.20,0.18,0.39),panels)
		armor_plate(hull,Vector3(d*0.48,2.02,0.62),Vector3(0.35,0.66,0.27),black)
		for j in range(4): box(hull,Vector3(d*0.48,1.82+float(j)*0.11,0.765),Vector3(0.24,0.035,0.035),chrome)
	# Seat and instruments visible through the parked mech windshield.
	armor_plate(hull,Vector3(0,1.99,0.19),Vector3(0.36,0.53,0.13),black)
	box(hull,Vector3(0,1.75,0.02),Vector3(0.40,0.13,0.39),black)
	box(hull,Vector3(0,2.26,0.14),Vector3(0.25,0.17,0.12),black)
	for side in [-1,1]:
		var d := float(side)
		var display := box(hull,Vector3(d*0.37*width,1.92,-0.10),Vector3(0.25,0.22,0.06),black)
		display.rotation_degrees.y = d*18
		box(hull,Vector3(d*0.37*width,1.92,-0.145),Vector3(0.18,0.15,0.016),glow)
	mech_canopy(hull,Vector3(0,2.05,-0.15),1.20*width,0.79,0.66,glass,chrome,glow)
	armor_plate(hull,Vector3(0,1.63,-0.47),Vector3(0.68,0.18,0.20),black)
	box(hull,Vector3(0,1.65,-0.58),Vector3(0.27,0.025,0.014),glow)
	armor_plate(hull,Vector3(0,2.57,0.03),Vector3(0.72,0.19,0.49),panels)
	box(hull,Vector3(0,2.57,-0.23),Vector3(0.22,0.045,0.015),glow)
	for side in [-1,1]:
		var d := float(side)
		var x := d*0.98*width
		mech_cylinder(hull,Vector3(x,2.13,0.02),0.24,0.40,black,Vector3(0,0,90))
		armor_plate(hull,Vector3(x,2.19,0.0),Vector3(0.64,0.49,0.69),panels,Vector3(0,0,d*13))
		armor_plate(hull,Vector3(x,1.91,0.07),Vector3(0.31,0.37,0.34),steel)
		mech_cylinder(hull,Vector3(x+d*0.12,1.80,0.08),0.055,0.34,gold)
		mech_cylinder(hull,Vector3(x,1.56,0),0.14,0.36,black,Vector3(0,0,90))
		armor_plate(hull,Vector3(x,1.36,-0.14),Vector3(0.44,0.40,0.47),panels,Vector3(8,0,d*4))
		mech_cylinder(hull,Vector3(x+d*0.20,1.39,0.06),0.043,0.27,gold)
		box(hull,Vector3(x,1.39,-0.39),Vector3(0.18,0.026,0.015),glow)
		armor_plate(hull,Vector3(x,1.07,-0.11),Vector3(0.25,0.18,0.25),black)
		for j in range(4):
			armor_plate(hull,Vector3(x-0.085+float(j)*0.057,0.94,-0.12),Vector3(0.045,0.14,0.12),steel)
		var antenna := armor_plate(hull,Vector3(d*0.42,2.72,0.22),Vector3(0.08,0.40,0.12),steel,Vector3(-15,0,-d*15))
		var number := sign3d(hull,Vector3(x,2.24,-0.37),"03" if idx==1 else "01",0.00155)
		number.modulate = Color("293137")
		number.rotation_degrees.y = 180.0
		for j in range(3):
			var mark := box(hull,Vector3(x-0.08+float(j)*0.07,2.09,-0.37),Vector3(0.045,0.065,0.012),stripe)
			mark.rotation_degrees.z = -28

'''+s[end:]
# The stock mech finish follows the reference. Weapon colors and existing skin IDs stay unchanged.
replace("panel.albedo_color = Color(COS_COLORS[cos_mech])","panel.albedo_color = Color(\"edf0ee\") if cos_mech==0 else Color(COS_COLORS[cos_mech])")
# Thin, real transparent canopy in the first-person cockpit; existing screens stay inside it.
replace("func build_mech_interior() -> void:\n","""func build_mech_interior() -> void:
	var canopy_frame := material(Color("53606a"),0.56)
	var canopy_glow := material(Color("69deef"),0.0,0.7)
	mech_canopy(mech_cockpit,Vector3(0,1.70,-0.79),1.48,1.15,0.67,glass_mech_material(),canopy_frame,canopy_glow)
""")
p.write_text(s)
test=Path("game/check_startup.gd")
t=test.read_text()
anchor='\tprint("STARTUP TEST OK: world, player, network, locker and starter inventory")'
assert t.count(anchor)==1
t=t.replace(anchor,'''	var hulls = world.get("mechs")
	for hull in hulls:
		var windows = hull.find_children("TransparentWindshield","MeshInstance3D",true,false)
		if windows.size()!=1 or windows[0].material_override.transparency!=BaseMaterial3D.TRANSPARENCY_ALPHA:
			push_error("GLASS MECH TEST: missing transparent exterior canopy")
			quit(1)
			return
	var cabin_windows = world.get("mech_cockpit").find_children("TransparentWindshield","MeshInstance3D",true,false)
	if cabin_windows.size()!=1:
		push_error("GLASS MECH TEST: missing cockpit canopy")
		quit(1)
		return
	print("GLASS MECH TEST OK: two faceted hulls and transparent pilot canopy")
'''+anchor,1)
test.write_text(t)
print("GLASS MECH: procedural bevel armor, gold actuators, cyan trim, transparent faceted cockpit, existing movement and skins retained")
