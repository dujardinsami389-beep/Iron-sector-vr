from pathlib import Path
p=Path("game/main.gd")
s=p.read_text()
def replace(old,new):
    global s
    if s.count(old)!=1: raise RuntimeError("World content anchor: "+repr(old[:100]))
    s=s.replace(old,new,1)
replace("var story_stage := 0","""const SITE_NAMES := ["QUARTIER RESIDENTIEL","CENTRE COMMERCIAL","STATION SERVICE","CENTRALE NOVA","DEPOT LOGISTIQUE","OBSERVATOIRE","CENTRE DE RECHERCHE","PARC GENESIS"]
const SITE_POS := [Vector3(-66,0,-156),Vector3(65,0,-166),Vector3(12,0,-260),Vector3(65,0,-305),Vector3(-62,0,-415),Vector3(-110,0,-560),Vector3(55,0,-640),Vector3(-65,0,-665)]
const CACHE_POS := [Vector3(-66,0,-143),Vector3(65,0,-183),Vector3(65,0,-292),Vector3(-62,0,-402),Vector3(-110,0,-547),Vector3(55,0,-626)]
const DELIVERY_FROM := [Vector3(12,0,-260),Vector3(-62,0,-415),Vector3(65,0,-166)]
const DELIVERY_TO := [Vector3(65,0,-305),Vector3(100,0,-330),Vector3(-66,0,-156)]
const DELIVERY_TIMES := [80.0,100.0,90.0]
const AIR_TOUR := [Vector3(0,55,-620),Vector3(-110,65,-560),Vector3(0,55,-205)]
var world_discovered: Array[int] = []
var world_archives: Array[int] = []
var world_delivered: Array[int] = []
var world_tour_done := false
var world_bonus := 0
var world_sites: Array[Label3D] = []
var world_cache_nodes: Array[Node3D] = []
var world_delivery_nodes: Array[Node3D] = []
var world_air_nodes: Array[Node3D] = []
var world_delivery_id := -1
var world_delivery_left := 0.0
var world_air_index := 0
var world_activity_notice := ""
var story_stage := 0""")
replace("\tbuild_flight_vehicle()\n\teye.far","\tbuild_flight_vehicle()\n\tbuild_world_content()\n\teye.far")
replace("func story_refresh() -> void:","""func world_activity_load() -> void:
	var cfg := ConfigFile.new()
	if cfg.load("user://genesis_activities_v1.cfg")!=OK: return
	for i in range(SITE_NAMES.size()):
		if bool(cfg.get_value("sites",str(i),false)): world_discovered.append(i)
	for i in range(CACHE_POS.size()):
		if bool(cfg.get_value("archives",str(i),false)): world_archives.append(i)
	for i in range(DELIVERY_FROM.size()):
		if bool(cfg.get_value("deliveries",str(i),false)): world_delivered.append(i)
	world_tour_done = bool(cfg.get_value("air","completed",false))
	world_bonus = world_discovered.size()*100+world_archives.size()*150+world_delivered.size()*400+(600 if world_tour_done else 0)

func world_activity_save() -> void:
	var cfg := ConfigFile.new()
	for i in world_discovered: cfg.set_value("sites",str(i),true)
	for i in world_archives: cfg.set_value("archives",str(i),true)
	for i in world_delivered: cfg.set_value("deliveries",str(i),true)
	cfg.set_value("air","completed",world_tour_done)
	cfg.save("user://genesis_activities_v1.cfg")

func world_landmark(center: Vector3, width: float, height: float, depth: float, wall: Material, trim: Material, glass: Material) -> void:
	var building := solid(center+Vector3(0,height*0.5,-depth*0.5-5.0),Vector3(width,height,depth),wall)
	box(building,Vector3(0,height*0.5+0.13,0),Vector3(width+0.7,0.26,depth+0.7),trim)
	for floor_id in range(1,maxi(2,int(height/2.5))):
		for col_id in range(maxi(1,int(width/3.2))):
			var x := -width*0.5+1.6+float(col_id)*3.2
			box(building,Vector3(x,float(floor_id)*2.5-height*0.5,depth*0.5+0.04),Vector3(2.1,1.3,0.08),glass)
	box(building,Vector3(0,1.25-height*0.5,depth*0.5+0.07),Vector3(2.2,2.5,0.15),trim)

func build_world_content() -> void:
	world_activity_load()
	var wall := textured(Color("a7a5a0"),"res://textures/concrete.png",0.7)
	var brick := textured(Color("aa8b7b"),"res://textures/brick.png",0.8)
	var road := textured(Color("616a6f"),"res://textures/asphalt.png",0.55)
	var trim := material(Color("485861"),0.45)
	var glass := material(Color("314b60"),0.35)
	glass.roughness = 0.22
	var green := material(Color("506647"))
	var amber := material(Color("ffbb65"),0.0,0.8)
	var aqua := material(Color("71e4d8"),0.0,0.7)
	for i in range(SITE_POS.size()):
		var pos: Vector3 = SITE_POS[i]
		var label := sign3d(self,pos+Vector3(0,2.8,0),SITE_NAMES[i],0.0045)
		label.billboard = BaseMaterial3D.BILLBOARD_ENABLED
		world_sites.append(label)
		# Flat access road from the main axis to every landmark.
		solid(Vector3(pos.x*0.5,-0.09,pos.z),Vector3(absf(pos.x)+10.0,0.18,7.0),road)
		if i==0:
			for n in range(4):
				world_landmark(pos+Vector3(-21+float(n)*14,0,0),10.0,7.5+float(n%2)*2.5,11.0,brick,trim,glass)
		elif i==1:
			world_landmark(pos,28.0,8.0,18.0,wall,trim,glass)
			for n in range(4):
				box(self,pos+Vector3(-12.0+float(n)*8.0,0.04,6.0),Vector3(0.10,0.04,4.0),amber)
		elif i==2:
			world_landmark(pos+Vector3(8,0,-8),12.0,4.0,8.0,wall,trim,glass)
			for x in [-4.0,4.0]:
				solid(pos+Vector3(x,1.6,-1.0),Vector3(0.3,3.2,0.3),trim)
				box(self,pos+Vector3(x,0.7,0),Vector3(0.5,1.4,0.7),aqua)
			box(self,pos+Vector3(0,3.4,-1.0),Vector3(10,0.28,5),trim)
		elif i==3:
			world_landmark(pos,23.0,8.0,14.0,wall,trim,glass)
			for x in [-14.0,14.0]:
				mech_cylinder(self,pos+Vector3(x,5,-12),2.2,10.0,trim)
		elif i==4:
			world_landmark(pos,32.0,9.0,18.0,brick,trim,glass)
			for n in range(6):
				box(self,pos+Vector3(-15+float(n)*6,1.15,10.0),Vector3(4.5,2.3,3.0),trim if n%2==0 else wall)
		elif i==5:
			world_landmark(pos,15.0,7.0,14.0,wall,trim,glass)
			rounded_visual(self,pos+Vector3(0,7.0,-12.0),Vector3(12,6,12),trim)
		elif i==6:
			world_landmark(pos,26.0,12.0,19.0,wall,trim,glass)
			world_landmark(pos+Vector3(26,0,0),14.0,7.0,14.0,brick,trim,glass)
		else:
			box(self,pos+Vector3(0,0.02,-7.0),Vector3(34,0.04,22),green)
			for x in [-12.0,12.0]:
				for z in [-2.0,-15.0]:
					mech_cylinder(self,pos+Vector3(x,1.5,z),0.23,3.0,trim)
					rounded_visual(self,pos+Vector3(x,3.7,z),Vector3(3.2,3.6,3.2),green)
			for x in [-5.0,5.0]:
				box(self,pos+Vector3(x,0.5,-7.0),Vector3(2.7,0.16,0.68),brick)
	for i in range(CACHE_POS.size()):
		var node := Node3D.new()
		add_child(node)
		node.position = CACHE_POS[i]
		box(node,Vector3(0,0.35,0),Vector3(0.58,0.40,0.46),trim)
		box(node,Vector3(0,0.57,0),Vector3(0.38,0.035,0.28),amber)
		var tag := sign3d(node,Vector3(0,1.3,0),"ARCHIVE GENESIS %d" % (i+1),0.0032)
		tag.billboard = BaseMaterial3D.BILLBOARD_ENABLED
		world_cache_nodes.append(node)
	for i in range(DELIVERY_FROM.size()):
		var node := Node3D.new()
		add_child(node)
		node.position = DELIVERY_FROM[i]+Vector3(3.0,0,3.0)
		var tag := sign3d(node,Vector3(0,1.8,0),"LIVRAISON %d | VOITURE" % (i+1),0.0032)
		tag.billboard = BaseMaterial3D.BILLBOARD_ENABLED
		box(node,Vector3(0,0.15,0),Vector3(1.0,0.25,1.0),aqua)
		world_delivery_nodes.append(node)
	for i in range(AIR_TOUR.size()):
		var node := Node3D.new()
		add_child(node)
		node.position = AIR_TOUR[i]
		var ring := MeshInstance3D.new()
		var torus := TorusMesh.new()
		torus.inner_radius = 4.7
		torus.outer_radius = 5.0
		ring.mesh = torus
		ring.material_override = aqua
		ring.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
		node.add_child(ring)
		ring.rotation.x = PI/2.0
		var tag := sign3d(node,Vector3(0,6,0),"CIRCUIT AERIEN %d/3" % (i+1),0.008)
		tag.billboard = BaseMaterial3D.BILLBOARD_ENABLED
		world_air_nodes.append(node)
	world_activity_refresh()

func world_activity_refresh() -> void:
	for i in range(world_sites.size()):
		world_sites[i].text = SITE_NAMES[i]+(" | VISITE" if i in world_discovered else " | A DECOUVRIR")
	for i in range(world_cache_nodes.size()): world_cache_nodes[i].visible = not (i in world_archives)
	for i in range(world_delivery_nodes.size()): world_delivery_nodes[i].visible = not (i in world_delivered) and world_delivery_id!=i
	for i in range(world_air_nodes.size()): world_air_nodes[i].visible = not world_tour_done and flight_active and i==world_air_index

func world_activity_tick(delta: float) -> void:
	if net==null or net.mode!=0 or lobby or finished: return
	var pos := rig.global_position
	var changed := false
	if not flight_active:
		for i in range(SITE_POS.size()):
			if not (i in world_discovered) and pos.distance_to(SITE_POS[i])<9.0:
				world_discovered.append(i)
				world_bonus += 100
				world_activity_notice = "LIEU DECOUVERT : "+SITE_NAMES[i]+" +100"
				changed = true
		for i in range(CACHE_POS.size()):
			if not (i in world_archives) and pos.distance_to(CACHE_POS[i])<2.8:
				world_archives.append(i)
				world_bonus += 150
				world_activity_notice = "ARCHIVE GENESIS RECUPEREE +150"
				changed = true
	if world_delivery_id<0 and car_id>=0 and not flight_active:
		for i in range(DELIVERY_FROM.size()):
			if not (i in world_delivered) and pos.distance_to(DELIVERY_FROM[i]+Vector3(3,0,3))<4.0:
				world_delivery_id = i
				world_delivery_left = DELIVERY_TIMES[i]
				world_activity_notice = "LIVRAISON : REJOINS "+str(DELIVERY_TO[i])
				break
	if world_delivery_id>=0:
		world_delivery_left -= delta
		if car_id<0 or world_delivery_left<=0.0:
			world_delivery_id = -1
			world_activity_notice = "LIVRAISON INTERROMPUE | REESSAIE AU DEPOT"
		elif pos.distance_to(DELIVERY_TO[world_delivery_id])<5.0:
			world_delivered.append(world_delivery_id)
			world_delivery_id = -1
			world_bonus += 400
			world_activity_notice = "LIVRAISON REUSSIE +400"
			changed = true
	if flight_active and not world_tour_done and world_air_index<AIR_TOUR.size():
		if pos.distance_to(AIR_TOUR[world_air_index])<15.0:
			world_air_index += 1
			if world_air_index==AIR_TOUR.size():
				world_tour_done = true
				world_bonus += 600
				world_activity_notice = "CIRCUIT AERIEN TERMINE +600"
				changed = true
			else:
				world_activity_notice = "CIRCUIT AERIEN : "+str(world_air_index)+"/3"
	if not flight_active and not world_tour_done: world_air_index = 0
	world_activity_refresh()
	if changed: world_activity_save()

func world_activity_hud() -> String:
	var info := "EXPLORATION %d/8 | ARCHIVES %d/6 | BONUS %d" % [world_discovered.size(),world_archives.size(),world_bonus]
	if world_delivery_id>=0:
		var target: Vector3 = DELIVERY_TO[world_delivery_id]
		info += "\\nLIVRAISON : %ds | %dm" % [int(ceil(world_delivery_left)),int(rig.global_position.distance_to(target))]
	elif flight_active and not world_tour_done:
		info += "\\nCIRCUIT AERIEN %d/3 | %dm" % [world_air_index,int(rig.global_position.distance_to(AIR_TOUR[world_air_index]))]
	if not world_activity_notice.is_empty(): info += "\\n"+world_activity_notice
	return info

func story_refresh() -> void:""")
replace("func story_update(delta: float) -> void:\n\tif net==null or net.mode!=0 or lobby or finished: return","func story_update(delta: float) -> void:\n\tif net==null or net.mode!=0 or lobby or finished: return\n\tworld_activity_tick(delta)")
replace('\t\tt += "\\nGENESIS : "+STORY_TITLES[story_stage]','\t\tt += "\\nGENESIS : "+STORY_TITLES[story_stage]+"\\n"+world_activity_hud()')
p.write_text(s)
test=Path("game/check_startup.gd")
t=test.read_text()
anchor='\tprint("STARTUP TEST OK: world, player, network, locker and starter inventory")'
assert t.count(anchor)==1
t=t.replace(anchor,'''	if world.get("world_sites").size()!=8 or world.get("world_cache_nodes").size()!=6 or world.get("world_delivery_nodes").size()!=3 or world.get("world_air_nodes").size()!=3:
		push_error("WORLD CONTENT TEST: missing landmarks or activities")
		quit(1)
		return
	print("WORLD CONTENT TEST OK: 8 sites, 6 archives, 3 deliveries, 3 air checkpoints")
'''+anchor,1)
test.write_text(t)
print("WORLD CONTENT: 8 landmark sites, 6 collectible archives, 3 timed deliveries, optional 3-stage flight tour, saved discovery rewards")
