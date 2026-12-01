from pathlib import Path
base=Path("game")
p=base/"coop.gd"
s=p.read_text()
def replace(old,new):
    global s
    if s.count(old)!=1: raise RuntimeError("Large room anchor: "+repr(old[:100]))
    s=s.replace(old,new,1)
replace("const GAME_PORT := 28670","""const GAME_PORT := 28670
const ROOM_DEFAULT_CAPACITY := 24
const ROOM_MAX_CAPACITY := 32
const ROOM_PROTOCOL := "IRON_SECTOR_45"
var room_capacity := ROOM_DEFAULT_CAPACITY
var room_capacity_from_host := ROOM_DEFAULT_CAPACITY

func load_room_capacity() -> void:
	var cfg := ConfigFile.new()
	if cfg.load("user://room_settings.cfg")==OK:
		room_capacity = clampi(int(cfg.get_value("room","capacity",ROOM_DEFAULT_CAPACITY)),2,ROOM_MAX_CAPACITY)
	room_capacity_from_host = room_capacity

@rpc("authority","call_remote","reliable")
func room_capacity_info(value: int) -> void:
	room_capacity_from_host = clampi(value,2,ROOM_MAX_CAPACITY)
""")
replace("if peer.create_server(GAME_PORT,3,4) != OK:","""load_room_capacity()
		if peer.create_server(GAME_PORT,room_capacity-1,4) != OK:""")
replace('message = "COOP / HOTE"','message = "SALON / HOTE"')
replace('message = "Connexion IP privee..."','message = "Connexion directe au serveur..."')
replace('message = "COOP / CONNECTE"','message = "SALON / CONNECTE"')
replace('beacon.put_packet("IRON_SECTOR_05".to_utf8_buffer())','beacon.put_packet(ROOM_PROTOCOL.to_utf8_buffer())')
replace('packet.get_string_from_utf8() == "IRON_SECTOR_05"','packet.get_string_from_utf8() == ROOM_PROTOCOL')
replace("\t\tphone_counter += 1\n\t\tphone_directory[id]", "\t\tphone_counter += 1\n\t\tphone_directory[id]")
replace("\tphone_publish()\n\nfunc phone_publish()","\tphone_publish()\n\tif id!=1 and multiplayer.get_peers().has(id): room_capacity_info.rpc_id(id,room_capacity)\n\nfunc phone_publish()")
# Use the host roster to count players, including clients when connected to host only.
replace("var count := 1+multiplayer.get_peers().size() if connected else 1","""var count := 1+multiplayer.get_peers().size() if connected else 1
	if connected and not phone_directory.is_empty(): count = phone_directory.size()
	var capacity := room_capacity if multiplayer.is_server() else room_capacity_from_host""")
replace('return "%s | %d joueur(s) | %s%s\\nY/V : parler • X/M : couper reception • B/F : lampe" % [message,count,mic," | SON COUPE" if voice_muted else ""]','return "%s | %d/%d joueurs | %s%s\\nY/V : parler • X/M : couper reception • B/F : lampe" % [message,count,capacity,mic," | SON COUPE" if voice_muted else ""]')
# Limit pose update frequency in larger rooms. Hide distant avatar meshes, preserving networking.
replace("\tif tick < 0.075: return","\tvar interval := 0.125 if phone_directory.size()>12 else 0.075\n\tif tick < interval: return")
replace("\trefresh_owner_badge(id,h.origin)","\tvar local_head: Vector3 = game.eye.global_position\n\tvar avatar_root: Node3D = a[0]\n\tavatar_root.visible = local_head.distance_to(h.origin)<85.0\n\trefresh_owner_badge(id,h.origin)")
p.write_text(s)
p=base/"main.gd"
s=p.read_text()
for old,new in [('"CREER COOP"','"CREER SALON 24 JOUEURS"'),('"REJOINDRE WI-FI"','"REJOINDRE SALON WI-FI"'),('"REJOINDRE PAR IP"','"REJOINDRE SERVEUR IP"'),('ADRESSE IPv4 PRIVEE','ADRESSE IPv4 DU SERVEUR')]:
    if old not in s: raise RuntimeError("Room menu anchor: "+old)
    s=s.replace(old,new)
p.write_text(s)
test=base/"check_startup.gd"
t=test.read_text()
anchor='\tprint("STARTUP TEST OK: world, player, network, locker and starter inventory")'
assert t.count(anchor)==1
t=t.replace(anchor,'''	var room_net = world.get("net")
	if room_net.get("room_capacity")!=24:
		push_error("ROOM TEST: expected 24 total places")
		quit(1)
		return
	print("ROOM TEST OK: 24 places configured; real multiplayer load test still required")
'''+anchor,1)
test.write_text(t)
print("LARGE ROOMS: 24 total slots by default, configurable 2-32, room occupancy, protocol version and reduced pose traffic")
