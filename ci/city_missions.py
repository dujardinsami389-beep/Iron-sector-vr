from pathlib import Path
p=Path("game/main.gd")
s=p.read_text()
def replace(old,new):
    global s
    if s.count(old)!=1: raise RuntimeError("Unexpected source: "+old[:100])
    s=s.replace(old,new,1)
replace("var city_reward := 0","""var city_reward := 0
var city_contract_state := 0
var city_contract_timer := 0.0
var city_contract_score := 0
var city_contract_nodes: Array[Node3D] = []
var city_contract_collected: Array[bool] = [false,false,false]
var city_contract_sign: Label3D
var city_contract_start := Vector3(-12,0,-85)
var city_contract_end := Vector3(12,0,-115)
var city_contract_positions: Array[Vector3] = [Vector3(-12,0,-101),Vector3(12,0,-85),Vector3(-12,0,-116)]
var city_contract_notice := ""
var city_contract_notice_time := 0.0""")
replace("func build_city_extension() -> void:","""func build_city_contracts() -> void:
	var concrete := textured(Color("929a9a"),"res://textures/concrete.png",0.9)
	var metal := material(Color("253139"),0.4)
	var gold := material(Color("ffce66"),0.0,1.0)
	var cyan := material(Color("63e3e1"),0.0,1.0)
	var dark := material(Color("17272d"),0.2)
	# Fictional training circuit, not a real-world security simulation.
	for side in [-1,1]:
		var x := float(side)*12.0
		for z in [-85.0,-101.0,-116.0]:
			box(self,Vector3(x,0.025,z),Vector3(5.5,0.04,5.5),metal)
			solid(Vector3(x+float(side)*2.65,1.3,z),Vector3(0.20,2.6,5.5),concrete)
			box(self,Vector3(x,2.65,z),Vector3(5.5,0.16,5.5),dark)
			for offset in [-2.4,2.4]:
				box(self,Vector3(x-float(side)*2.4,1.3,z+offset),Vector3(0.12,2.6,0.12),metal)
				box(self,Vector3(x,0.06,z+offset),Vector3(5.0,0.05,0.08),cyan)
	box(self,city_contract_start+Vector3(0,0.06,0),Vector3(2.4,0.10,2.4),gold)
	city_contract_sign = sign3d(self,city_contract_start+Vector3(0,2.10,0),"CONTRAT : CIRCUIT DE RECUPERATION",0.0032)
	city_contract_sign.billboard = BaseMaterial3D.BILLBOARD_ENABLED
	for i in range(city_contract_positions.size()):
		var beacon := Node3D.new()
		add_child(beacon)
		beacon.position = city_contract_positions[i]
		box(beacon,Vector3(0,0.36,0),Vector3(0.62,0.72,0.62),dark)
		var core := box(beacon,Vector3(0,1.1,0),Vector3(0.40,0.40,0.40),cyan)
		core.name = "Core"
		var label := sign3d(beacon,Vector3(0,1.7,0),"MODULE %d" % (i+1),0.003)
		label.billboard = BaseMaterial3D.BILLBOARD_ENABLED
		beacon.hide()
		city_contract_nodes.append(beacon)
	box(self,city_contract_end+Vector3(0,0.08,0),Vector3(3.2,0.12,3.2),gold)
	var extract := sign3d(self,city_contract_end+Vector3(0,2.0,0),"VALIDATION DU CONTRAT",0.0032)
	extract.billboard = BaseMaterial3D.BILLBOARD_ENABLED

func reset_city_contract() -> void:
	city_contract_state = 0
	city_contract_timer = 0.0
	city_contract_collected.fill(false)
	for node in city_contract_nodes: node.hide()

func update_city_contract(delta: float) -> void:
	if net.mode != 0 or finished: return
	city_contract_notice_time = maxf(0.0,city_contract_notice_time-delta)
	if city_contract_state == 0:
		if car_id < 0 and mech_id < 0 and mech_distance(rig.global_position,city_contract_start)<1.1:
			city_contract_state = 1
			city_contract_timer = 150.0
			for node in city_contract_nodes: node.show()
	elif city_contract_state == 1 or city_contract_state == 2:
		city_contract_timer = maxf(0.0,city_contract_timer-delta)
		if city_contract_timer <= 0.0:
			city_contract_notice = "CONTRAT EXPIRE - RETOUR AU DEPART"
			city_contract_notice_time = 5.0
			reset_city_contract()
		else:
			if city_contract_state == 1:
				for i in range(city_contract_nodes.size()):
					if city_contract_collected[i]: continue
					var core := city_contract_nodes[i].get_node("Core") as Node3D
					core.rotate_y(delta*1.6)
					if mech_distance(rig.global_position,city_contract_positions[i]) < 1.15:
						city_contract_collected[i] = true
						city_contract_nodes[i].hide()
				if city_contract_collected.count(true)==3: city_contract_state = 2
			elif mech_distance(rig.global_position,city_contract_end)<1.6:
				city_reward += 750
				city_contract_score += 1
				city_contract_notice = "CONTRAT REUSSI +750 CREDITS"
				city_contract_notice_time = 5.0
				reset_city_contract()
	if city_contract_state == 1:
		city_hint += " | MODULES %d/3 | %ds" % [city_contract_collected.count(true),int(ceil(city_contract_timer))]
	elif city_contract_state == 2:
		city_hint += " | REJOINS VALIDATION | %ds" % int(ceil(city_contract_timer))
	elif city_contract_notice_time>0.0:
		city_hint += " | "+city_contract_notice
	if city_contract_sign != null:
		city_contract_sign.text = "CIRCUIT DE RECUPERATION | %d TERMINE(S)" % city_contract_score

func build_city_extension() -> void:""")
replace("\tbuild_city_extension()\n","\tbuild_city_extension()\n\tbuild_city_contracts()\n")
replace("\tupdate_city_car(delta)\n","\tupdate_city_car(delta)\n\tupdate_city_contract(delta)\n")
# Do not display a stale mech prompt while driving.
replace("\tif not mech_hint.is_empty() and not finished:","\tif car_id < 0 and not mech_hint.is_empty() and not finished:")
p.write_text(s)
print("CITY V16: repeatable recovery contract, six open city bays, timer, three modules and virtual reward")
