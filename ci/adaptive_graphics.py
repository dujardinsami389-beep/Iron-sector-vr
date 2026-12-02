from pathlib import Path
p=Path("game/main.gd")
s=p.read_text()
def replace(old,new):
    global s
    if s.count(old)!=1: raise RuntimeError("Adaptive graphics anchor: "+repr(old[:110]))
    s=s.replace(old,new,1)
replace("var sunset_is_near := false","""var sunset_is_near := false
var adaptive_enabled := true
var adaptive_level := 2
var adaptive_sample_clock := 0.0
var adaptive_fps_average := 0.0
var adaptive_samples := 0
var adaptive_low_samples := 0
var adaptive_high_samples := 0
var adaptive_warmup := 5.0
var adaptive_preferred := -1
var adaptive_fps := 0.0
var adaptive_toggle_held := true""")
replace("func graphics_apply(save: bool = true) -> void:","""func adaptive_apply(level: int) -> void:
	adaptive_level = clampi(level,0,graphics_quality)
	var budget := adaptive_level
	if is_instance_valid(graphics_sun):
		graphics_sun.shadow_enabled = budget>=1
		graphics_sun.directional_shadow_max_distance = 55.0 if budget==2 else 28.0
	for probe in graphics_probes:
		probe.visible = budget>=1
	for patch in cinematic_wet_surfaces:
		patch.visible = budget==2
	for lamp in cinematic_lights:
		lamp.visible = budget>=1

func adaptive_tick(delta: float) -> void:
	if not xr_mode or lobby or finished:
		return
	if adaptive_preferred!=graphics_quality:
		adaptive_preferred = graphics_quality
		adaptive_apply(graphics_quality)
		adaptive_warmup = 5.0
		adaptive_low_samples = 0
		adaptive_high_samples = 0
	if not adaptive_enabled: return
	adaptive_warmup = maxf(0.0,adaptive_warmup-delta)
	if adaptive_warmup>0.0: return
	adaptive_sample_clock += delta
	if adaptive_sample_clock<1.0: return
	adaptive_sample_clock = 0.0
	var fps: float = Engine.get_frames_per_second()
	if fps<=0.0: return
	adaptive_fps = fps
	adaptive_fps_average = fps if adaptive_samples==0 else lerpf(adaptive_fps_average,fps,0.35)
	adaptive_samples += 1
	# Conservative thresholds: do not promise a specific headset refresh rate.
	if adaptive_fps_average<65.0:
		adaptive_low_samples += 1
		adaptive_high_samples = 0
	elif adaptive_fps_average>=72.0:
		adaptive_high_samples += 1
		adaptive_low_samples = 0
	else:
		adaptive_low_samples = 0
		adaptive_high_samples = 0
	if adaptive_low_samples>=3 and adaptive_level>0:
		adaptive_apply(adaptive_level-1)
		adaptive_warmup = 8.0
		adaptive_low_samples = 0
		adaptive_high_samples = 0
	elif adaptive_high_samples>=18 and adaptive_level<graphics_quality:
		adaptive_apply(adaptive_level+1)
		adaptive_warmup = 10.0
		adaptive_low_samples = 0
		adaptive_high_samples = 0

func adaptive_text() -> String:
	return "GPU "+GRAPHICS_NAMES[adaptive_level]+" | "+str(int(adaptive_fps))+" FPS | AUTO "+("ON" if adaptive_enabled else "OFF")

func graphics_apply(save: bool = true) -> void:""")
replace("\tgraphics_quality = clampi(graphics_quality,0,2)\n","\tgraphics_quality = clampi(graphics_quality,0,2)\n\tadaptive_preferred = graphics_quality\n\tadaptive_level = graphics_quality\n\tadaptive_warmup = 5.0\n\tadaptive_low_samples = 0\n\tadaptive_high_samples = 0\n")
replace('\t\tcfg.set_value("video","quality",graphics_quality)\n','\t\tcfg.set_value("video","quality",graphics_quality)\n\t\tcfg.set_value("video","adaptive",adaptive_enabled)\n')
replace('\t\tgraphics_quality = clampi(int(cfg.get_value("video","quality",2)),0,2)\n','\t\tgraphics_quality = clampi(int(cfg.get_value("video","quality",2)),0,2)\n\t\tadaptive_enabled = bool(cfg.get_value("video","adaptive",true))\n')
replace("\tregion_update(delta)\n\tsunset_tick(delta)","\tadaptive_tick(delta)\n\tregion_update(delta)\n\tsunset_tick(delta)")
replace("\tsunset_details.visible = graphics_quality>=1\n\tif is_instance_valid(sunset_ultra_detail): sunset_ultra_detail.visible = graphics_quality>=1\n\tif graphics_quality<1: return","\tsunset_details.visible = adaptive_level>=1\n\tif is_instance_valid(sunset_ultra_detail): sunset_ultra_detail.visible = adaptive_level>=1\n\tif adaptive_level<1: return")
replace("230.0 if graphics_quality==2 else 115.0","230.0 if adaptive_level==2 else 115.0")
replace("120.0 if graphics_quality==2 else 65.0","120.0 if adaptive_level==2 else 65.0")
# Keep the requested graphical ceiling selected by the player. Add a dedicated automatic-budget switch to the locker.
assert s.count("COS_NAMES.size()+7)")>=2
s=s.replace("COS_NAMES.size()+7)","COS_NAMES.size()+8)")
replace("\t\telif cos_selected == COS_NAMES.size()+6:\n\t\t\tgraphics_quality", """		elif cos_selected == COS_NAMES.size()+7:
			adaptive_enabled = not adaptive_enabled
			graphics_apply()
			cos_notice = "AUTO GRAPHISMES "+("ON" if adaptive_enabled else "OFF")
		elif cos_selected == COS_NAMES.size()+6:
			graphics_quality""")
replace('\telif cos_selected == COS_NAMES.size()+6:\n\t\tcos_details.text =','''	elif cos_selected == COS_NAMES.size()+7:
		cos_details.text = "AUTO GRAPHISMES : "+("ON" if adaptive_enabled else "OFF")+"\\nA : ACTIVER / DESACTIVER\\nAjuste les effets selon les FPS"
		cos_preview(-1)
	elif cos_selected == COS_NAMES.size()+6:
		cos_details.text =''')
replace('return ("MONDE 10 x 100 KM | AXE NORD %.1f KM" % distance)+"\\n"+regional_hud()','return ("MONDE 10 x 100 KM | AXE NORD %.1f KM" % distance)+"\\n"+regional_hud()+"\\n"+adaptive_text()')
p.write_text(s)
test=Path("game/check_startup.gd")
t=test.read_text()
anchor='\tprint("STARTUP TEST OK: world, player, network, locker and starter inventory")'
assert t.count(anchor)==1
t=t.replace(anchor,'''	world.set("graphics_quality",2)
	world.call("adaptive_apply",0)
	if world.get("adaptive_level")!=0 or world.get("graphics_quality")!=2:
		push_error("ADAPTIVE TEST: user quality ceiling was overwritten")
		quit(1)
		return
	world.call("adaptive_apply",2)
	if world.get("adaptive_level")!=2:
		push_error("ADAPTIVE TEST: restore failed")
		quit(1)
		return
	print("ADAPTIVE TEST OK: runtime visual budgets preserve selected graphics quality")
'''+anchor,1)
test.write_text(t)
print("ADAPTIVE GRAPHICS: opt-in/out automatic FPS-based effect budgets, conservative hysteresis, saved preference, HUD telemetry")
