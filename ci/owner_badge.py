from pathlib import Path
p=Path("game/coop.gd")
s=p.read_text()
def replace(old,new):
    global s
    if s.count(old)!=1: raise RuntimeError("Unexpected source: "+old[:100])
    s=s.replace(old,new,1)
replace("var avatars := {}","""var avatars := {}
# Populated only by trusted server-side identity verification (not a client RPC).
var verified_roles: Dictionary = {}
var owner_badges: Dictionary = {}

func set_verified_peer_role(peer_id: int, role: String) -> void:
	if not multiplayer.is_server() or not connected: return
	if peer_id != 1 and not multiplayer.get_peers().has(peer_id): return
	if role not in ["founder","developer","player"]: return
	if role == "player":
		verified_roles.erase(peer_id)
	else:
		verified_roles[peer_id] = role

func refresh_owner_badge(peer_id: int, head_position: Vector3) -> void:
	if not owner_badges.has(peer_id): return
	var badge: Label3D = owner_badges[peer_id]
	badge.global_position = head_position + Vector3(0,0.38,0)
	badge.visible = verified_roles.get(peer_id,"player") == "founder"
""")
replace("\t\tsnapshot.rpc(state)","\t\tsnapshot.rpc(state,verified_roles)")
replace("\t\tavatars[id] = [root,head,body,lh,rh]","""		avatars[id] = [root,head,body,lh,rh]
		var badge := Label3D.new()
		badge.name = "OwnerBadge"
		badge.text = "OWNER"
		badge.font_size = 56
		badge.pixel_size = 0.0015
		badge.modulate = Color("ffd66b")
		badge.outline_modulate = Color("20170b")
		badge.outline_size = 12
		badge.billboard = BaseMaterial3D.BILLBOARD_ENABLED
		badge.no_depth_test = false
		badge.visible = false
		root.add_child(badge)
		owner_badges[id] = badge""")
replace("\ta[4].global_transform = r","\ta[4].global_transform = r\n\trefresh_owner_badge(id,h.origin)")
replace("func snapshot(state: Array) -> void:\n\tvar ids := {}","""func snapshot(state: Array, server_roles: Dictionary) -> void:
	# The authority RPC is sent by the host, never by ordinary clients.
	verified_roles = server_roles.duplicate()
	for peer_id in owner_badges.keys():
		if avatars.has(peer_id):
			var remote_head: Node3D = avatars[peer_id][1]
			refresh_owner_badge(peer_id,remote_head.global_position)
	var ids := {}""")
replace("func _remove_peer(id: int) -> void:\n","func _remove_peer(id: int) -> void:\n\towner_badges.erase(id)\n\tverified_roles.erase(id)\n")
replace("\tfor id in avatars.keys(): _remove_peer(id)","\tfor id in avatars.keys(): _remove_peer(id)\n\tverified_roles.clear()\n\towner_badges.clear()")
p.write_text(s)
print("OWNER BADGE: gold overhead label, replicated host role, default hidden; identity provider integration pending")
