from pathlib import Path
import json, shutil, zipfile, struct
base=Path("game")
p=base/"main.gd"
s=p.read_text()
def replace(old,new):
    global s
    if s.count(old)!=1: raise RuntimeError("Unexpected source: "+repr(old[:100]))
    s=s.replace(old,new,1)

# Validate and optimize owner-provided GLB packs; retain original if simplification fails.
from hashlib import sha256
import re, subprocess, tempfile
dest=base/"gun_assets"
dest.mkdir(exist_ok=True)
paths=[]
report=[]
seen=set()
names=set()
def inspect(data):
    if len(data)<20 or len(data)>30*1024*1024 or data[:4]!=b"glTF":
        raise ValueError("Invalid GLB header")
    version,length=struct.unpack_from("<II",data,4)
    if version!=2 or length!=len(data): raise ValueError("Invalid GLB size/version")
    n,kind=struct.unpack_from("<I4s",data,12)
    if kind!=b"JSON" or 20+n>len(data): raise ValueError("Invalid GLB JSON")
    doc=json.loads(data[20:20+n])
    if any("uri" in entry and not str(entry["uri"]).startswith("data:") for key in ["images","buffers"] for entry in doc.get(key,[])):
        raise ValueError("External resource not permitted")
    if set(doc.get("extensionsRequired",[])) & {"KHR_draco_mesh_compression","EXT_meshopt_compression","KHR_mesh_quantization","KHR_texture_basisu"}:
        raise ValueError("Unsupported compressed GLB")
    triangles=0
    textured=False
    for mesh in doc.get("meshes",[]):
        for prim in mesh.get("primitives",[]):
            if prim.get("mode",4)!=4: continue
            idx=prim.get("indices",prim.get("attributes",{}).get("POSITION"))
            if idx is not None: triangles+=doc["accessors"][idx]["count"]//3
            mat_idx=prim.get("material")
            if mat_idx is not None:
                pbr=doc["materials"][mat_idx].get("pbrMetallicRoughness",{})
                textured |= "TEXCOORD_0" in prim.get("attributes",{}) and "baseColorTexture" in pbr
    if triangles<=0 or not textured: raise ValueError("Model has no textured triangle surface")
    return triangles,len(doc.get("images",[]))
def stage(name,data):
    if len(paths)>=50: return
    stem=re.sub(r"[^a-zA-Z0-9_-]+","_",Path(name).stem)[:70]
    digest=sha256(data).hexdigest()
    if digest in seen or stem in names: return
    try:
        before,images=inspect(data)
    except Exception as e:
        print("::warning::Rejected GLB "+stem+": "+str(e))
        return
    seen.add(digest); names.add(stem)
    target=dest/f"{len(paths):03d}_{stem}.glb"
    after=before
    if before>16000 and shutil.which("gltf-transform"):
        try:
            with tempfile.TemporaryDirectory() as td:
                src=Path(td)/"input.glb"
                out=Path(td)/"output.glb"
                src.write_bytes(data)
                subprocess.run(["gltf-transform","simplify",str(src),str(out),"--ratio","0.35","--error","0.005"],check=True,timeout=60,stdout=subprocess.DEVNULL,stderr=subprocess.PIPE)
                simplified=out.read_bytes()
                count,new_images=inspect(simplified)
                if 0<count<before and new_images>=images:
                    data=simplified
                    after=count
        except Exception as e:
            print("::warning::LOD simplification unavailable for "+stem+"; original retained: "+str(e)[:160])
    target.write_bytes(data)
    paths.append("res://gun_assets/"+target.name)
    report.append({"id":len(paths)-1,"name":stem,"source_sha256":digest,"triangles_before":before,"triangles_after":after,"bytes":len(data)})
    print(f"GUN ASSET READY {stem}: {before} -> {after} triangles")
source=Path("assets/guns")
if source.exists():
    for path in sorted(source.rglob("*.glb")):
        if len(paths)>=50: break
        if path.stat().st_size<=30*1024*1024: stage(path.name,path.read_bytes())
    for path in sorted(source.glob("*.zip")):
        if len(paths)>=50: break
        try:
            with zipfile.ZipFile(path) as z:
                for info in z.infolist():
                    if len(paths)>=50: break
                    if info.filename.lower().endswith(".glb") and info.file_size<=30*1024*1024:
                        stage(info.filename,z.read(info))
        except (OSError,zipfile.BadZipFile) as e:
            print("::warning::Cannot read "+path.name+": "+str(e))
(base/"gun_asset_manifest.gd").write_text("extends RefCounted\nconst MODELS := "+json.dumps(paths)+"\nconst NAMES := "+json.dumps([r["name"] for r in report])+"\n")
(base/"gun_assets"/"import_report.json").write_text(json.dumps({"count":len(paths),"expected":50,"models":report},indent=2))
if len(paths)<50: print(f"::warning::Arsenal assets incomplete: {len(paths)}/50 staged; keep fallback visual.")

# Reuse all 100 animated profiles, but keep the imported model's texture detail.
shader=(base/"cosmetic_flow.gdshader").read_text()
anchor="uniform bool animated = true;"
assert shader.count(anchor)==1
shader=shader.replace(anchor,anchor+"""
uniform sampler2D original_albedo : source_color, hint_default_white, filter_linear_mipmap;
uniform sampler2D original_normal : hint_normal, filter_linear_mipmap;
uniform sampler2D original_roughness : hint_default_white, filter_linear_mipmap;
uniform sampler2D original_metallic : hint_default_white, filter_linear_mipmap;
uniform vec4 original_tint : source_color = vec4(1.0);
uniform vec2 original_uv_scale = vec2(1.0);
uniform vec2 original_uv_offset = vec2(0.0);
uniform float original_roughness_factor = 1.0;
uniform float original_metallic_factor = 0.0;
uniform float original_normal_scale = 1.0;
uniform bool has_normal = false;
uniform bool static_skin = false;
uniform int rough_channel = 0;
uniform int metal_channel = 0;
float channel_value(vec4 v, int channel) {
    if (channel == 1) return v.g;
    if (channel == 2) return v.b;
    if (channel == 3) return v.a;
    if (channel == 4) return dot(v.rgb,vec3(0.2126,0.7152,0.0722));
    return v.r;
}
""",1)
old="""    ALBEDO = mix(base_color.rgb,accent_color.rgb,f*0.85);
    METALLIC = 0.58;
    ROUGHNESS = 0.42;
    EMISSION = accent_color.rgb*clamp(f,0.0,1.0)*0.25;"""
assert shader.count(old)==1
shader=shader.replace(old,"""    vec2 uv0 = UV*original_uv_scale+original_uv_offset;
    vec3 original = texture(original_albedo,uv0).rgb*original_tint.rgb;
    float lum = dot(original,vec3(0.2126,0.7152,0.0722));
    // Preserve dark details heuristically on single-material baked models.
    float mask = smoothstep(0.075,0.28,lum)*0.72;
    float wave = static_skin ? 0.75 : clamp(f,0.0,1.0);
    vec3 paint = mix(base_color.rgb,accent_color.rgb,wave);
    ALBEDO = mix(original,paint*(0.35+0.65*lum),mask);
    METALLIC = clamp(original_metallic_factor*channel_value(texture(original_metallic,uv0),metal_channel),0.0,1.0);
    ROUGHNESS = clamp(original_roughness_factor*channel_value(texture(original_roughness,uv0),rough_channel),0.04,1.0);
    if (has_normal) {
        NORMAL_MAP = texture(original_normal,uv0).rgb;
        NORMAL_MAP_DEPTH = original_normal_scale;
    }
    EMISSION = static_skin ? vec3(0.0) : accent_color.rgb*wave*mask*0.18;""",1)
(base/"gun_skin_pbr.gdshader").write_text(shader)
(base/"gun_skin_adapter.gd").write_text('''extends RefCounted
const SHADER = preload("res://gun_skin_pbr.gdshader")
var bindings: Array[Dictionary] = []

# Bind a freshly instantiated imported visual. Do not modify shared asset resources.
func bind_model(root: Node3D) -> void:
	bindings.clear()
	for child in root.find_children("*","MeshInstance3D",true,false):
		var mi := child as MeshInstance3D
		if mi.mesh == null: continue
		for surface in range(mi.mesh.get_surface_count()):
			var mat := mi.get_active_material(surface) as StandardMaterial3D
			if mat == null or mat.transparency != BaseMaterial3D.TRANSPARENCY_DISABLED: continue
			var key := (str(mi.name)+" "+str(mat.resource_name)).to_lower()
			var skip := false
			for word in ["glass","lens","rubber","grip","sight","optic","magazine","trigger","wood"]:
				if key.contains(word):
					skip = true
					break
			if skip: continue
			var fx := ShaderMaterial.new()
			fx.shader = SHADER
			fx.set_shader_parameter("original_tint",mat.albedo_color)
			if mat.albedo_texture != null: fx.set_shader_parameter("original_albedo",mat.albedo_texture)
			fx.set_shader_parameter("original_uv_scale",Vector2(mat.uv1_scale.x,mat.uv1_scale.y))
			fx.set_shader_parameter("original_uv_offset",Vector2(mat.uv1_offset.x,mat.uv1_offset.y))
			fx.set_shader_parameter("original_roughness_factor",mat.roughness)
			fx.set_shader_parameter("original_metallic_factor",mat.metallic)
			fx.set_shader_parameter("rough_channel",int(mat.roughness_texture_channel))
			fx.set_shader_parameter("metal_channel",int(mat.metallic_texture_channel))
			if mat.roughness_texture != null: fx.set_shader_parameter("original_roughness",mat.roughness_texture)
			if mat.metallic_texture != null: fx.set_shader_parameter("original_metallic",mat.metallic_texture)
			if mat.normal_enabled and mat.normal_texture != null:
				fx.set_shader_parameter("original_normal",mat.normal_texture)
				fx.set_shader_parameter("has_normal",true)
				fx.set_shader_parameter("original_normal_scale",mat.normal_scale)
			bindings.append({"mesh":mi,"surface":surface,"original":mi.get_surface_override_material(surface),"fx":fx})

func apply_skin(id: int, color: Color, profile: Dictionary, moving: bool) -> void:
	for entry in bindings:
		var mi: MeshInstance3D = entry["mesh"]
		if not is_instance_valid(mi): continue
		var surface: int = entry["surface"]
		if id == 0:
			mi.set_surface_override_material(surface,entry["original"])
			continue
		var fx: ShaderMaterial = entry["fx"]
		fx.set_shader_parameter("accent_color",color)
		fx.set_shader_parameter("base_color",profile.get("base",color.darkened(0.65)))
		fx.set_shader_parameter("pattern",profile.get("pattern",0))
		fx.set_shader_parameter("flow_speed",profile.get("speed",1.0))
		fx.set_shader_parameter("flow_scale",profile.get("scale",1.0))
		fx.set_shader_parameter("flow_angle",profile.get("angle",0.0))
		fx.set_shader_parameter("static_skin",id<8)
		fx.set_shader_parameter("animated",moving)
		mi.set_surface_override_material(surface,fx)
''')
replace("var cos_swatch_mesh: MeshInstance3D","""var cos_swatch_mesh: MeshInstance3D
const GUN_ASSETS = preload("res://gun_asset_manifest.gd")
const GUN_SKIN_ADAPTER = preload("res://gun_skin_adapter.gd")
var cos_gun_adapter = GUN_SKIN_ADAPTER.new()
var cos_gun_preview: Node3D
var cos_gun_index := 0
var cos_gun_label := ""
var cos_last_preview_id := -2
var cos_gun_choice := ""
var cos_preview_turn := 0.0
var cos_preview_index_loaded := -1
""".rstrip())
replace("func cos_preview(id: int) -> void:","""func cos_gun_load_preview() -> void:
	if cos_preview_index_loaded == cos_gun_index and is_instance_valid(cos_gun_preview): return
	cos_preview_index_loaded = -1
	if is_instance_valid(cos_gun_preview):
		cos_gun_preview.queue_free()
	cos_gun_preview = null
	cos_gun_adapter.bindings.clear()
	cos_last_preview_id = -2
	cos_gun_label = "ASSETS GLB A IMPORTER"
	if GUN_ASSETS.MODELS.is_empty(): return
	var path: String = GUN_ASSETS.MODELS[cos_gun_index]
	var scene := load(path) as PackedScene
	if scene == null: return
	var imported := scene.instantiate() as Node3D
	if imported == null: return
	cos_gun_preview = Node3D.new()
	cos_panel.add_child(cos_gun_preview)
	cos_gun_preview.position = Vector3(0,-0.23,0.18)
	cos_preview_turn = 0.0
	cos_gun_preview.add_child(imported)
	var bounds := AABB()
	var found := false
	for child in imported.find_children("*","MeshInstance3D",true,false):
		var mesh := child as MeshInstance3D
		if mesh.mesh == null: continue
		var local_box: AABB = (imported.global_transform.affine_inverse()*mesh.global_transform)*mesh.get_aabb()
		bounds = bounds.merge(local_box) if found else local_box
		found = true
	var extent := maxf(bounds.size.x,maxf(bounds.size.y,bounds.size.z))
	if not found or extent<0.0001:
		cos_gun_preview.queue_free()
		cos_gun_preview = null
		return
	imported.scale = Vector3.ONE*(0.68/extent)
	imported.position = -bounds.get_center()*(0.68/extent)
	cos_gun_adapter.bind_model(imported)
	cos_preview_index_loaded = cos_gun_index
	cos_gun_choice = GUN_ASSETS.NAMES[cos_gun_index]
	cos_gun_label = cos_gun_choice.replace("_"," ")
	cos_gun_preview.hide()

func cos_preview(id: int) -> void:
	if id>=0 and cos_target==0 and not is_instance_valid(cos_gun_preview): cos_gun_load_preview()
	var show_model := id>=0 and cos_target==0 and is_instance_valid(cos_gun_preview)
	if is_instance_valid(cos_gun_preview):
		cos_gun_preview.visible = show_model
	cos_swatch_mesh.visible = not show_model
	if show_model:
		cos_gun_preview.rotation.y = float(Time.get_ticks_msec()%24000)/24000.0*TAU if cos_motion else 0.0
		if cos_last_preview_id != id:
			var profile := {}
			if id>=8:
				var k := id-8
				profile = {"base":Color(COS_FLOW_BASE[k]),"pattern":COS_FLOW_PATTERNS[k],"speed":COS_FLOW_SPEEDS[k],"scale":COS_FLOW_SCALES[k],"angle":COS_FLOW_ANGLES[k]}
			cos_gun_adapter.apply_skin(id,Color(COS_COLORS[id]),profile,cos_motion)
			cos_last_preview_id = id
		return
""".rstrip())
replace('\tcfg.set_value("inventory","motion",cos_motion)','\tcfg.set_value("inventory","motion",cos_motion)\n\tcfg.set_value("inventory","preview_model",cos_gun_choice)')
replace('\tcos_motion = bool(cfg.get_value("inventory","motion",true))','\tcos_motion = bool(cfg.get_value("inventory","motion",true))\n\tcos_gun_choice = str(cfg.get_value("inventory","preview_model",""))\n\tvar saved_index: int = GUN_ASSETS.NAMES.find(cos_gun_choice)\n\tcos_gun_index = maxi(0,saved_index)')
replace("COS_NAMES.size()+5)","COS_NAMES.size()+6)") if s.count("COS_NAMES.size()+5)")==1 else None
# The catalog adds two navigation paths using the same wrap size.
s=s.replace("COS_NAMES.size()+5)","COS_NAMES.size()+6)")
replace("\t\tif cos_selected == 0: cos_unlock()\n\t\telif cos_selected == COS_NAMES.size()+2:","""		if cos_selected == 0: cos_unlock()
		elif cos_selected == COS_NAMES.size()+5:
			if not GUN_ASSETS.MODELS.is_empty():
				cos_gun_index = posmod(cos_gun_index+1,GUN_ASSETS.MODELS.size())
				cos_gun_load_preview()
				cos_save()
		elif cos_selected == COS_NAMES.size()+2:""")
replace('\t\t\tcos_motion = not cos_motion','\t\t\tcos_motion = not cos_motion\n\t\t\tcos_last_preview_id = -2')
replace("\t\tcos_preview(-1)\n\telif cos_selected == COS_NAMES.size()+2:","""		cos_preview(-1)
	elif cos_selected == COS_NAMES.size()+5:
		cos_details.text = "MODELE 3D | %s\\nA : MODELE SUIVANT (%d disponibles)" % [cos_gun_label,GUN_ASSETS.MODELS.size()]
		cos_target = 0
		cos_preview(cos_weapon)
	elif cos_selected == COS_NAMES.size()+2:""".replace('MODELE 3D | %s\nA','MODELE 3D | %s\\nA'))
p.write_text(s)
print("GUN SKINS: texture-preserving shader adapter; imported-model locker preview; "+str(len(paths))+" GLBs staged. No weapon gameplay changes.")
