"""Simplify the generated Genesis menu without changing mode IDs or desktop shortcuts."""
from pathlib import Path

path = Path("game/main.gd")
source = path.read_text()


def replace(old, new):
    global source
    if source.count(old) != 1:
        raise RuntimeError(f"Unexpected Genesis menu source: {old[:110]!r}")
    source = source.replace(old, new, 1)


replace(
    'const ROW_Y := [0.58,0.40,0.22,0.04,-0.14,-0.32,-0.50,-0.68]',
    '''const GENESIS_HOME: Array[int] = [0, 6, 7, -1]
const GENESIS_SECONDARY: Array[int] = [1, 2, 3, 5, 4, -1]
var menu_secondary := false
var menu_cards: Array[Node3D] = []
var menu_page_title: Label3D''',
)
replace('func make_vr_menu() -> void:', r'''func menu_modes() -> Array[int]:
	return GENESIS_SECONDARY if menu_secondary else GENESIS_HOME

func menu_slot_y(slot: int) -> float:
	return 0.53 - float(slot) * (0.214 if menu_secondary else 0.34)

func menu_card_title(mode_id: int) -> String:
	match mode_id:
		0: return "SOLO"
		7: return "VOITURE"
		-1: return "RETOUR" if menu_secondary else "MULTIJOUEUR"
	return MENU_TITLES[mode_id]

func menu_refresh_cards() -> void:
	var modes := menu_modes()
	menu_page_title.text = "PROJECT GENESIS  /  RESEAU & OPTIONS" if menu_secondary else "PROJECT GENESIS  /  ACCUEIL"
	for slot in range(menu_cards.size()):
		var visible_slot := slot < modes.size()
		menu_cards[slot].visible = visible_slot
		if not visible_slot:
			continue
		var mode_id: int = modes[slot]
		menu_cards[slot].position.y = menu_slot_y(slot)
		menu_tile_meshes[slot].scale.y = 1.26 if menu_secondary else 1.58
		menu_markers[slot].scale.y = 1.26 if menu_secondary else 1.58
		menu_rows[slot].pixel_size = 0.00155 if menu_secondary else 0.00185
		menu_subtitles[slot].pixel_size = 0.00120 if menu_secondary else 0.00135
		menu_rows[slot].text = menu_card_title(mode_id)
		menu_subtitles[slot].text = MENU_SUBTITLES[mode_id] if mode_id >= 0 else ("Menu principal" if menu_secondary else "Salons et options")
		menu_markers[slot].visible = slot == menu_choice

func menu_activate_slot(slot: int) -> void:
	var modes := menu_modes()
	if not lobby or edit_address or slot < 0 or slot >= modes.size():
		return
	var mode_id: int = modes[slot]
	if mode_id >= 0:
		choose_mode(mode_id)
		return
	menu_secondary = not menu_secondary
	# Consume a simultaneous controller press when gaze already changed pages.
	if xr_mode:
		last_menu = menu_confirm()
	menu_choice = 0 if menu_secondary else GENESIS_HOME.size() - 1
	gaze_armed = false
	gaze_row = -1
	gaze_time = 0.0
	menu_progress.hide()
	menu_refresh_cards()

func make_vr_menu() -> void:''')
replace('\tmenu_markers.clear()', '\tmenu_markers.clear()\n\tmenu_cards.clear()')
replace(
    '\tmenu_text(menu_panel,Vector3(0,0.755,0.015),"PROJECT GENESIS   |   MENU PRINCIPAL",0.00165,34,Color("6fd9e0"))',
    '\tmenu_page_title = menu_text(menu_panel,Vector3(0,0.755,0.015),"",0.00165,34,Color("6fd9e0"))',
)
start = source.index('\tfor i in range(MENU_TITLES.size()):', source.index('func make_vr_menu()'))
end = source.index('\tbox(menu_panel,Vector3(0.66,-0.01,0)', start)
source = source[:start] + '''	for i in range(MENU_TITLES.size()):
		var card := Node3D.new()
		menu_panel.add_child(card)
		menu_cards.append(card)
		var tile_mat := menu_flat(Color("142333"))
		var tile := box(card,Vector3(-0.52,0,0.001),Vector3(1.24,0.160,0.021),tile_mat)
		menu_tile_mats.append(tile_mat)
		menu_tile_meshes.append(tile)
		var marker := box(card,Vector3(-1.11,0,0.018),Vector3(0.015,0.126,0.01),aqua)
		menu_markers.append(marker)
		menu_text(card,Vector3(-1.03,0.009,0.024),"%02d" % (i+1),0.0012,29,Color("82abb7"))
		menu_rows.append(menu_text(card,Vector3(-0.43,0.030,0.025),"",0.00155,36,Color.WHITE))
		menu_subtitles.append(menu_text(card,Vector3(-0.43,-0.035,0.025),"",0.00120,30,Color("9fb5c8")))
''' + source[end:]
replace('\tgaze_armed = false\n\nfunc update_vr_menu', '\tgaze_armed = false\n\tmenu_refresh_cards()\n\nfunc update_vr_menu')
replace(
    '\t\t\t\tfor i in range(MENU_TITLES.size()):\n\t\t\t\t\tif absf(hit.y-ROW_Y[i]) < 0.080: row_hit = i',
    '\t\t\t\tfor i in range(menu_modes().size()):\n\t\t\t\t\tif absf(hit.y-menu_slot_y(i)) < (0.099 if menu_secondary else 0.124): row_hit = i',
)
replace('\t\t\tchoose_mode(row_hit)', '\t\t\tmenu_activate_slot(row_hit)')
replace(
    '\tmenu_detail_title.text = MENU_TITLES[selected]\n\tmenu_detail_text.text = MENU_DETAIL[selected]',
    r'''	var mode_id: int = menu_modes()[selected]
	menu_detail_title.text = menu_card_title(mode_id)
	menu_detail_text.text = MENU_DETAIL[mode_id] if mode_id >= 0 else ("Reviens au\nmenu principal." if menu_secondary else "Cree un salon ou\nrejoins tes amis.")''',
)
for expression in ('menu_choice - int(signf(axis))', 'menu_choice+1', 'menu_choice-1'):
    replace(f'posmod({expression},MENU_TITLES.size())', f'posmod({expression},menu_modes().size())')
replace('\t\t\t\tchoose_mode(menu_choice)', '\t\t\t\tmenu_activate_slot(menu_choice)')
replace(
    '\t\t\tupdate_vr_menu(delta)\n\t\t\tif not lobby: return',
    '\t\t\tupdate_vr_menu(delta)\n\t\t\tif not lobby: return\n\t\t\tif not is_instance_valid(menu_panel):\n\t\t\t\tlast_menu = menu_confirm()\n\t\t\t\treturn',
)
old_footer = '"A / gachette : valider | B : suivant | X : precedent"'
if source.count(old_footer) != 2:
    raise RuntimeError("Unexpected Genesis menu footer")
source = source.replace(old_footer, '"Stick / B / X : naviguer    |    A / gachette : valider"')
path.write_text(source)
