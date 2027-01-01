extends SceneTree
var out=OS.get_environment("ASTRA_MOTIONS")+"/"
var cam=Camera3D.new()
var sun=DirectionalLight3D.new()
func _initialize(): run.call_deferred()
func shot(tag):
    for i in 4:await RenderingServer.frame_post_draw
    var img=root.get_texture().get_image()
    img.save_png(out+tag+".png")
func aim(target,offset,size):
    cam.size=size
    cam.position=target+offset
    cam.look_at(target)
func run():
    root.content_scale_mode=Window.CONTENT_SCALE_MODE_DISABLED
    var world=Node3D.new()
    root.add_child(world)
    var env=Environment.new()
    env.background_mode=Environment.BG_COLOR
    env.background_color=Color("899eb3")
    env.ambient_light_source=Environment.AMBIENT_SOURCE_COLOR
    env.ambient_light_color=Color.WHITE
    env.ambient_light_energy=.30
    var we=WorldEnvironment.new()
    we.environment=env
    world.add_child(we)
    sun.rotation_degrees=Vector3(-40,157,0)
    sun.light_energy=.96
    sun.shadow_enabled=true
    sun.directional_shadow_max_distance=9
    world.add_child(sun)
    var floor_node=MeshInstance3D.new()
    var plane=PlaneMesh.new()
    plane.size=Vector2(14,14)
    var mat=StandardMaterial3D.new()
    mat.albedo_color=Color("77889a")
    plane.material=mat
    floor_node.mesh=plane
    world.add_child(floor_node)
    world.add_child(cam)
    cam.projection=Camera3D.PROJECTION_ORTHOGONAL
    var actor=load("res://scenes/characters/Character.tscn").instantiate()
    world.add_child(actor)
    await process_frame
    actor.get_node("AnimationTree").active=false
    var player=actor.get_node("Animations")
    player.callback_mode_process=AnimationMixer.ANIMATION_CALLBACK_MODE_PROCESS_MANUAL
    var sk=actor.find_children("*","Skeleton3D",true,false)[0]
    var disk=sk.get_node("DuelDiskMount").get_child(0)
    var dp=disk.find_children("*","AnimationPlayer",true,false)[0]
    dp.callback_mode_process=AnimationMixer.ANIMATION_CALLBACK_MODE_PROCESS_MANUAL
    print("MOUNT ",disk.name," ",dp.get_animation_list())
    for m in sk.find_children("*","MeshInstance3D",true,false):
        if m.skin:
            for j in m.mesh.get_surface_count(): print("MESH ",m.name," ",m.get_active_material(j).resource_name)
    var src=load("res://shortlist.glb").instantiate()
    var ap=src.find_children("*","AnimationPlayer",true,false)[0]
    var lib=player.get_animation_library("")
    for key in ap.get_animation_list():
        if not key.begins_with("trial"): continue
        var clip=ap.get_animation(key).duplicate(true)
        for j in clip.get_track_count():
            var path=clip.track_get_path(j)
            clip.track_set_path(j,NodePath(str(actor.get_path_to(sk))+":"+str(path.get_subname(0))))
        lib.add_animation(key,clip)
        print("TRIAL ",key," ",clip.length)
    src.free()
    for key in ["talk","trial_314","trial_56","win","trial_403","idle","trial_338"]:
        var win=key in ["win","trial_403"]
        disk.visible=win
        dp.play("disk_deploy")
        dp.seek(dp.current_animation_length,true)
        player.play(key)
        var size=2.39 if win else 1.48
        aim(Vector3(.33 if win else 0,1.04 if win else 1.19,0),Vector3(-.95,.36,-4),size)
        var frames=roundi(player.current_animation_length*18)
        for k in frames:
            player.seek(k/18.0,true)
            await RenderingServer.frame_post_draw
            await RenderingServer.frame_post_draw
            root.get_texture().get_image().save_png(out+key+"_%03d.png"%k)
    quit()
