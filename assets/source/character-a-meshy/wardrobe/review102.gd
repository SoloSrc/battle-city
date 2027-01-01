extends SceneTree
var out=OS.get_environment("ASTRA_TEST")+"/"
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
    var spec=JSON.parse_string(FileAccess.get_file_as_string("res://assets/source/characters/animations/manifest.json"))
    var fraction={"walk":.15,"run":.17,"take_damage":.143,"win":.38,"lose":.40,"duel_ready":.65,"play_card":.55}
    var arm=sk.find_bone("LeftLowerArm")
    var rest=sk.get_bone_global_rest(arm)
    var check=Transform3D.IDENTITY
    var seen=false
    var worst=0.0
    var samples=0
    for clip in spec.clips:
        var duel=clip not in ["idle","walk","run","turn_l","turn_r","talk"]
        disk.visible=duel
        dp.play("disk_deploy")
        dp.seek(dp.current_animation_length,true)
        player.play(clip)
        player.seek(player.current_animation_length*fraction.get(clip,.5),true)
        aim(Vector3(.36 if duel else 0,.95,0),Vector3(-1.65,.75,-4),(2.33 if duel else 2.06) if clip!="win" else 2.43)
        await shot(clip)
        if clip=="duel_idle":
            aim(Vector3(.44,1.18,.18),Vector3(-.25,2,-2.8),1.85)
            await shot("mount")
        if clip=="idle":
            aim(Vector3(0,1.58,0),Vector3(-1.7,.08,-2),.56)
            await shot("portrait")
            aim(Vector3(0,.91,0),Vector3(0,0,-3),1.98)
            await shot("front")
        for j in 13:
            player.seek(player.current_animation_length*j/12.0,true)
            sk.force_update_all_bone_transforms()
            await process_frame
            var offset=(sk.global_transform*sk.get_bone_global_pose(arm)).affine_inverse()*disk.global_transform
            if not seen:
                check=offset
                seen=true
            worst=max(worst,offset.origin.distance_to(check.origin),offset.basis.x.distance_to(check.basis.x),offset.basis.y.distance_to(check.basis.y))
            samples+=1
    print("DISK TEST ",samples," ",worst," ",check.origin)
    disk.visible=false
    aim(Vector3(0,.91,0),Vector3(-2.55,.36,-3.3),2.05)
    for clip in ["walk","run"]:
        player.play(clip)
        for j in (30 if clip=="walk" else 21):
            player.seek(j/30.0,true)
            await shot("cycle_"+clip+"%02d"%j)
    player.play("talk")
    player.seek(1.55,true)
    aim(Vector3(0,1.50,0),Vector3(-.9,.15,-3),.78)
    await shot("brown")
    var look=load("res://assets/characters/benchmark/colors/CharacterAPaletteReview.tscn").instantiate()
    var gold=look.get_node("Gold")
    for part in sk.find_children("*","MeshInstance3D",true,false):
        if part.name=="FaceMesh" or part.name=="Hair":
            var j=1 if part.name=="FaceMesh" else 0
            var material=gold.get_node("Head" if j==1 else "Hair").get_surface_override_material(j).duplicate()
            material.set_shader_parameter("shadow_push",.25 if j==0 else 0.0)
            part.set_surface_override_material(j,material)
    await shot("gold")
    look.free()
    disk.visible=true
    player.play("duel_idle")
    player.seek(.5,true)
    dp.seek(dp.current_animation_length,true)
    aim(Vector3(.17,1.335,.14),Vector3(2.1,.8,-3),1.36)
    await shot("alternate")
    quit()
