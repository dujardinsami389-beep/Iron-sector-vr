from pathlib import Path
import subprocess, shutil
base=Path("game")
folder=base/"media"
folder.mkdir(exist_ok=True)
# Original, synthetic video test pattern; no third-party media or streams.
if not shutil.which("ffmpeg"):
    raise RuntimeError("ffmpeg required to generate local video test")
subprocess.run(["ffmpeg","-hide_banner","-loglevel","error","-y","-f","lavfi","-i","testsrc2=size=480x270:rate=24","-t","10","-an","-c:v","libtheora","-q:v","5",str(folder/"demo.ogv")],check=True,timeout=60)
p=base/"main.gd"
s=p.read_text()
def replace(old,new):
    global s
    if s.count(old)!=1: raise RuntimeError("Video anchor: "+repr(old[:100]))
    s=s.replace(old,new,1)
replace('const MEDIA_NAMES := ["YouTube","Spotify"]','''const MEDIA_NAMES := ["YouTube","Spotify","Video locale"]
var media_video: VideoStreamPlayer
var media_video_view: SubViewport
var media_video_mesh: MeshInstance3D
var media_video_mode := false
var media_volume := 0.6''')
replace('\tfor i in range(2):\n\t\tvar row := sign3d(media_screen,Vector3(0.012,0.053-float(i)*0.086,0.044),MEDIA_NAMES[i],0.00125)','\tfor i in range(MEDIA_NAMES.size()):\n\t\tvar row := sign3d(media_screen,Vector3(0.012,0.075-float(i)*0.061,0.044),MEDIA_NAMES[i],0.00105)')
replace('\tmedia_status.font_size = 28\n\trefresh_media_screen()','''	media_status.font_size = 28
	media_video_view = SubViewport.new()
	media_video_view.size = Vector2i(480,270)
	media_video_view.disable_3d = true
	media_video_view.render_target_update_mode = SubViewport.UPDATE_DISABLED
	media_screen.add_child(media_video_view)
	media_video = VideoStreamPlayer.new()
	media_video.expand = true
	media_video.size = Vector2(480,270)
	media_video.loop = true
	media_video.volume = media_volume
	media_video_view.add_child(media_video)
	media_video.stream = load("res://media/demo.ogv") as VideoStream
	var quad := QuadMesh.new()
	quad.size = Vector2(0.48,0.27)
	media_video_mesh = MeshInstance3D.new()
	media_video_mesh.mesh = quad
	var mat := StandardMaterial3D.new()
	mat.shading_mode = BaseMaterial3D.SHADING_MODE_UNSHADED
	mat.albedo_texture = media_video_view.get_texture()
	media_video_mesh.material_override = mat
	media_video_mesh.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	media_screen.add_child(media_video_mesh)
	media_video_mesh.position = Vector3(0,0.007,0.068)
	media_video_mesh.hide()
	refresh_media_screen()''')
replace('func refresh_media_screen() -> void:','''func media_close_video() -> void:
	media_video_mode = false
	if is_instance_valid(media_video):
		media_video.stop()
		media_video.paused = false
	if is_instance_valid(media_video_mesh): media_video_mesh.hide()
	if is_instance_valid(media_video_view): media_video_view.render_target_update_mode = SubViewport.UPDATE_DISABLED

func media_start_video() -> void:
	var local_path := "user://media/clip.ogv"
	if FileAccess.file_exists(local_path):
		var stream := VideoStreamTheora.new()
		stream.file = local_path
		media_video.stream = stream
	else:
		media_video.stream = load("res://media/demo.ogv") as VideoStream
	if media_video.stream == null:
		media_status.text = "Video indisponible"
		return
	media_video_mode = true
	media_video.paused = false
	media_video_view.render_target_update_mode = SubViewport.UPDATE_ALWAYS
	media_video_mesh.show()
	media_video.play()
	refresh_media_screen()

func refresh_media_screen() -> void:''')
replace('\tmedia_status.text = "Stick G | A : ouvrir | Y : retour" if media_open else "Y : MEDIA"','''	media_status.text = "Stick G | A : ouvrir | Y : retour" if media_open else "Y : MEDIA"
	if media_video_mode:
		media_heading.text = "LECTEUR VIDEO LOCAL"
		media_status.text = ("PAUSE" if media_video.paused else "LECTURE")+" | VOL %d%%" % int(round(media_volume*100.0))+" | A / Y"''')
replace('\t\tmedia_open = false\n\t\tmedia_toggle_held = toggle','\t\tif media_video_mode: media_close_video()\n\t\tmedia_open = false\n\t\tmedia_toggle_held = toggle')
replace('\t\tmedia_open = not media_open\n\t\tmedia_nav_held = true','\t\tif media_video_mode: media_close_video()\n\t\tmedia_open = not media_open\n\t\tmedia_nav_held = true')
replace('\tif absf(axis.y)>0.55 and not media_nav_held:','''	if media_video_mode:
		if absf(axis.y)>0.55 and not media_nav_held:
			media_volume = clampf(media_volume+0.1*signf(axis.y),0.0,1.0)
			media_video.volume = media_volume
			media_nav_held = true
			refresh_media_screen()
		elif absf(axis.y)<0.25:
			media_nav_held = false
		if confirm and not media_confirm_held:
			media_video.paused = not media_video.paused
			refresh_media_screen()
		media_confirm_held = confirm
		mech_a_held = confirm
		car_button_held = confirm
		return true
	if absf(axis.y)>0.55 and not media_nav_held:''')
replace('\t\tvar url := media_url(media_choice)\n\t\tif not url.is_empty():','''		var url := media_url(media_choice)
		if media_choice==2:
			media_start_video()
		elif not url.is_empty():''')
p.write_text(s)
test=base/"check_startup.gd"
t=test.read_text()
assert t.count("rows.size()!=2")==1
t=t.replace("rows.size()!=2","rows.size()!=3")
anchor='\tprint("STARTUP TEST OK: world, player, network, locker and starter inventory")'
assert t.count(anchor)==1
t=t.replace(anchor,'''	var video = world.get("media_video")
	var video_mesh = world.get("media_video_mesh")
	if not is_instance_valid(video) or not is_instance_valid(video_mesh) or video.stream == null or video_mesh.visible:
		push_error("VIDEO TEST: stream or cockpit surface unavailable")
		quit(1)
		return
	print("VIDEO TEST OK: imported local video, cockpit display, idle state")
'''+anchor,1)
test.write_text(t)
print("MECH VIDEO: native local Ogg Theora playback, pause, volume and 3D viewport; no third-party stream capture")
