from pathlib import Path
base=Path("game")
p=base/"main.gd"
s=p.read_text()
def replace(old,new):
    global s
    if s.count(old)!=1:
        raise RuntimeError("Unexpected source: "+old[:100])
    s=s.replace(old,new,1)
shader=base/"cosmetic_flow.gdshader"
shader.write_text("""shader_type spatial;
render_mode diffuse_burley, specular_schlick_ggx;

uniform vec4 base_color : source_color = vec4(0.06,0.08,0.11,1.0);
uniform vec4 accent_color : source_color = vec4(1.0,0.3,0.05,1.0);
uniform int pattern = 0;
uniform bool animated = true;

void fragment() {
    float t = animated ? TIME * 0.65 : 0.0;
    vec2 p = UV * 6.0;
    float f = 0.0;
    if (pattern == 0) {
        float a = sin(p.x*2.7 + sin(p.y*2.1+t)*1.6+t);
        float b = cos(p.y*3.3 - p.x*1.6 + t*0.7);
        f = smoothstep(0.62,0.92,1.0-abs(a*b));
    } else if (pattern == 1) {
        float wave = sin(p.x*1.3+p.y*0.8+t*1.5+sin(p.y*0.7)*1.2);
        f = smoothstep(-0.2,0.85,wave);
    } else if (pattern == 2) {
        float xline = abs(fract(p.x*1.25+p.y*0.35)-0.5);
        float yline = abs(fract(p.y*1.6)-0.5);
        float traces = 1.0-smoothstep(0.025,0.075,min(xline,yline));
        f = traces*(0.2+0.8*smoothstep(-0.4,0.9,sin(p.x+p.y-t*2.2)));
    } else {
        float bands = sin(p.x*1.8+p.y*1.4-t*1.7);
        f = smoothstep(0.40,0.97,bands);
    }
    ALBEDO = mix(base_color.rgb,accent_color.rgb,f*0.85);
    METALLIC = 0.58;
    ROUGHNESS = 0.42;
    EMISSION = accent_color.rgb*f*0.35;
}
""")
replace('const COS_NAMES := ["Urban Steel","Desert Sand","Arctic Blue","Crimson Circuit","Emerald Core","Violet Pulse","Titan Carbon","Solar Gold"]','const COS_NAMES := ["Urban Steel","Desert Sand","Arctic Blue","Crimson Circuit","Emerald Core","Violet Pulse","Titan Carbon","Solar Gold","Magma Flow","Aurora Circuit","Quantum Wave","Solar Storm"]')
replace('const COS_COLORS := ["697981","c4a572","81c5e8","b94048","2fae88","9565d9","343942","e6bc58"]','const COS_COLORS := ["697981","c4a572","81c5e8","b94048","2fae88","9565d9","343942","e6bc58","ff6433","45e8b3","9e71ff","f9d46d"]')
replace('const COS_RARITY := ["COMMUN","COMMUN","RARE","RARE","RARE","EPIQUE","EPIQUE","LEGENDAIRE"]','const COS_RARITY := ["COMMUN","COMMUN","RARE","RARE","RARE","EPIQUE","EPIQUE","LEGENDAIRE","EPIQUE","EPIQUE","LEGENDAIRE","LEGENDAIRE"]')
replace('const COS_WEIGHT := [30,30,9,9,9,5,5,3]','const COS_WEIGHT := [30,30,9,9,9,5,5,3,5,5,3,3]')
replace('var cos_swatch: StandardMaterial3D','''var cos_swatch: StandardMaterial3D
var cos_swatch_mesh: MeshInstance3D
var cos_motion := true
var cos_weapon_meshes: Array[MeshInstance3D] = []
var cos_mech_meshes: Array[MeshInstance3D] = []
var cos_mech_originals: Array[Material] = []
var cos_fx_weapon: ShaderMaterial
var cos_fx_mech: ShaderMaterial
var cos_fx_preview: ShaderMaterial
const COS_FLOW_SHADER = preload("res://cosmetic_flow.gdshader")
const COS_FLOW_BASE := ["281017","102d2c","1e163b","352b17"]''')
replace('\tcfg.set_value("inventory","mech",cos_mech)','\tcfg.set_value("inventory","mech",cos_mech)\n\tcfg.set_value("inventory","motion",cos_motion)')
replace('\tcos_mech = mech if cos_owned.has(mech) else 0','\tcos_mech = mech if cos_owned.has(mech) else 0\n\tcos_motion = bool(cfg.get_value("inventory","motion",true))')
replace('func cos_apply() -> void:\n\tif cos_shell != null:\n\t\tcos_shell.albedo_color = Color(COS_COLORS[cos_weapon])\n\tfor panel in cos_mech_materials:\n\t\tpanel.albedo_color = Color(COS_COLORS[cos_mech])','''func cos_make_flow() -> ShaderMaterial:
	var fx := ShaderMaterial.new()
	fx.shader = COS_FLOW_SHADER
	return fx

func cos_configure_flow(fx: ShaderMaterial, id: int) -> void:
	fx.set_shader_parameter("pattern",id-8)
	fx.set_shader_parameter("base_color",Color(COS_FLOW_BASE[id-8]))
	fx.set_shader_parameter("accent_color",Color(COS_COLORS[id]))
	fx.set_shader_parameter("animated",cos_motion)

func cos_prepare_flow() -> void:
	cos_fx_weapon = cos_make_flow()
	cos_fx_mech = cos_make_flow()
	cos_fx_preview = cos_make_flow()
	if is_instance_valid(gun_visual):
		for child in gun_visual.find_children("*","MeshInstance3D",true,false):
			var mesh := child as MeshInstance3D
			if mesh.material_override == cos_shell: cos_weapon_meshes.append(mesh)
	for robot in mechs:
		for child in robot.find_children("*","MeshInstance3D",true,false):
			var mesh := child as MeshInstance3D
			if cos_mech_materials.has(mesh.material_override):
				cos_mech_meshes.append(mesh)
				cos_mech_originals.append(mesh.material_override)

func cos_apply() -> void:
	if cos_fx_weapon == null: cos_prepare_flow()
	if cos_shell != null:
		cos_shell.albedo_color = Color(COS_COLORS[cos_weapon])
	for panel in cos_mech_materials:
		panel.albedo_color = Color(COS_COLORS[cos_mech])
	if cos_weapon >= 8: cos_configure_flow(cos_fx_weapon,cos_weapon)
	if cos_mech >= 8: cos_configure_flow(cos_fx_mech,cos_mech)
	for mesh in cos_weapon_meshes:
		mesh.material_override = cos_fx_weapon if cos_weapon >= 8 else cos_shell
	for i in range(cos_mech_meshes.size()):
		cos_mech_meshes[i].material_override = cos_fx_mech if cos_mech >= 8 else cos_mech_originals[i]

func cos_preview(id: int) -> void:
	if id >= 8:
		cos_configure_flow(cos_fx_preview,id)
		cos_swatch_mesh.material_override = cos_fx_preview
	else:
		cos_swatch.albedo_color = Color(COS_COLORS[id]) if id >= 0 else Color("e6bc58")
		cos_swatch_mesh.material_override = cos_swatch''')
replace('\tbox(cos_panel,Vector3(0,-0.21,0.03),Vector3(0.72,0.23,0.06),cos_swatch)','\tcos_swatch_mesh = box(cos_panel,Vector3(0,-0.21,0.03),Vector3(0.72,0.23,0.06),cos_swatch)')
replace('COS_NAMES.size()+1)','COS_NAMES.size()+2)')
replace('\t\tif cos_selected == 0: cos_unlock()\n\t\telse:','\t\tif cos_selected == 0: cos_unlock()\n\t\telif cos_selected == COS_NAMES.size()+1:\n\t\t\tcos_motion = not cos_motion\n\t\t\tcos_apply()\n\t\t\tcos_save()\n\t\t\tcos_notice = "ANIMATIONS ACTIVEES" if cos_motion else "ANIMATIONS REDUITES"\n\t\telse:')
replace('\t\tcos_swatch.albedo_color = Color("e6bc58")\n\telse:\n\t\tvar id := cos_selected-1','\t\tcos_preview(-1)\n\telif cos_selected == COS_NAMES.size()+1:\n\t\tcos_details.text = "MOUVEMENT DES SKINS : %s\\nA : MODIFIER" % ("ACTIF" if cos_motion else "REDUIT")\n\t\tcos_preview(0)\n\telse:\n\t\tvar id := cos_selected-1')
replace('\t\tcos_swatch.albedo_color = Color(COS_COLORS[id])\n\tcos_footer.text','\t\tif id >= 8: cos_details.text += "\\nSKIN ANIME"\n\t\tcos_preview(id)\n\tcos_footer.text')
p.write_text(s)
print("ANIMATED SKINS: four procedural shader patterns, preview, existing inventory compatible, reduced motion setting, no gameplay changes")
