extends Node3D

const ROAD_WIDTH := 18.0
const ROAD_LENGTH := 900.0
const MAX_SPEED := 82.0
const NITRO_SPEED := 112.0

var speed := 0.0
var distance := 0.0
var score := 0
var coins := 0
var nitro := 100.0
var lives := 3
var camera_mode := 0
var game_started := false
var game_over := false
var is_paused := false
var traffic: Array[Node3D] = []
var lane_markings: Array[Node3D] = []
var scenery: Array[Node3D] = []
var pickups: Array[Node3D] = []
var spawn_clock := 0.0
var coin_clock := 0.0
var player: Node3D
var camera: Camera3D
var hud: Label
var message: Label
var speed_label: Label
var nitro_bar: ProgressBar
var world_environment: WorldEnvironment
var rng := RandomNumberGenerator.new()

func _ready() -> void:
	rng.randomize()
	_setup_input()
	_build_world()
	_build_player()
	_build_camera()
	_build_hud()
	_show_start()

func _setup_input() -> void:
	var actions := {
		"accelerate": [KEY_UP, KEY_W],
		"brake": [KEY_DOWN, KEY_S],
		"steer_left": [KEY_LEFT, KEY_A],
		"steer_right": [KEY_RIGHT, KEY_D],
		"nitro": [KEY_SPACE],
		"camera": [KEY_C],
		"horn": [KEY_H],
		"pause": [KEY_ESCAPE, KEY_P]
	}
	for action in actions:
		if not InputMap.has_action(action):
			InputMap.add_action(action)
		for keycode in actions[action]:
			var event := InputEventKey.new()
			event.physical_keycode = keycode
			InputMap.action_add_event(action, event)

func _mat(color: Color, metallic := 0.0, roughness := 0.65) -> StandardMaterial3D:
	var material := StandardMaterial3D.new()
	material.albedo_color = color
	material.metallic = metallic
	material.roughness = roughness
	return material

func _box(parent: Node3D, size: Vector3, pos: Vector3, material: Material, name := "Mesh") -> MeshInstance3D:
	var mesh_instance := MeshInstance3D.new()
	var mesh := BoxMesh.new()
	mesh.size = size
	mesh_instance.mesh = mesh
	mesh_instance.position = pos
	mesh_instance.material_override = material
	mesh_instance.name = name
	parent.add_child(mesh_instance)
	return mesh_instance

func _cylinder(parent: Node3D, radius: float, height: float, pos: Vector3, material: Material, axis := Vector3(0, 0, 1)) -> MeshInstance3D:
	var item := MeshInstance3D.new()
	var mesh := CylinderMesh.new()
	mesh.top_radius = radius
	mesh.bottom_radius = radius
	mesh.height = height
	item.mesh = mesh
	item.position = pos
	item.material_override = material
	if axis == Vector3(0, 0, 1):
		item.rotation_degrees.z = 90
	parent.add_child(item)
	return item

func _build_world() -> void:
	var env := Environment.new()
	env.background_mode = Environment.BG_SKY
	var sky := Sky.new()
	var sky_mat := ProceduralSkyMaterial.new()
	sky_mat.sky_top_color = Color(0.12, 0.29, 0.48)
	sky_mat.sky_horizon_color = Color(0.72, 0.78, 0.76)
	sky_mat.ground_bottom_color = Color(0.12, 0.16, 0.13)
	sky_mat.ground_horizon_color = Color(0.45, 0.42, 0.32)
	sky.sky_material = sky_mat
	env.sky = sky
	env.ambient_light_source = Environment.AMBIENT_SOURCE_COLOR
	env.ambient_light_color = Color(0.72, 0.78, 0.86)
	env.ambient_light_energy = 0.65
	env.tonemap_mode = Environment.TONE_MAPPER_FILMIC
	world_environment = WorldEnvironment.new()
	world_environment.environment = env
	add_child(world_environment)

	var sun := DirectionalLight3D.new()
	sun.rotation_degrees = Vector3(-42, -28, 0)
	sun.light_energy = 1.25
	sun.shadow_enabled = true
	add_child(sun)

	var grass := _mat(Color(0.13, 0.28, 0.16))
	var asphalt := _mat(Color(0.095, 0.105, 0.12), 0.08, 0.92)
	var lane_mat := _mat(Color(0.88, 0.83, 0.63), 0.0, 0.8)
	var curb_mat := _mat(Color(0.88, 0.78, 0.57))
	_box(self, Vector3(250, 0.5, ROAD_LENGTH), Vector3(0, -0.55, -ROAD_LENGTH / 2), grass, "Landscape")
	_box(self, Vector3(ROAD_WIDTH, 0.22, ROAD_LENGTH), Vector3(0, -0.18, -ROAD_LENGTH / 2), asphalt, "AsphaltRoad")
	for side in [-1.0, 1.0]:
		_box(self, Vector3(0.45, 0.24, ROAD_LENGTH), Vector3(side * (ROAD_WIDTH / 2 + 0.25), -0.04, -ROAD_LENGTH / 2), curb_mat, "RoadEdge")
	for z in range(-int(ROAD_LENGTH), 0, 12):
		for lane in [-1, 1]:
			var stripe := _box(self, Vector3(0.13, 0.035, 5.0), Vector3(lane * 3.0, -0.045, float(z)), lane_mat, "LaneMarking")
			lane_markings.append(stripe)
	_build_city()
	_build_roadside_props()

func _build_city() -> void:
	var palettes := [Color(0.64, 0.43, 0.29), Color(0.73, 0.67, 0.52), Color(0.42, 0.49, 0.52), Color(0.76, 0.72, 0.61), Color(0.48, 0.39, 0.32)]
	for side in [-1.0, 1.0]:
		for i in range(34):
			var z := -float(i) * 18.0 - rng.randf_range(0.0, 12.0)
			var width := rng.randf_range(7.0, 14.0)
			var height := rng.randf_range(7.0, 34.0)
			var depth := rng.randf_range(9.0, 17.0)
			var building := Node3D.new()
			building.position = Vector3(side * rng.randf_range(17.0, 34.0), height / 2.0 - 0.2, z)
			add_child(building)
			scenery.append(building)
			_box(building, Vector3(width, height, depth), Vector3.ZERO, _mat(palettes[rng.randi_range(0, palettes.size()-1)]), "LagosBuilding")
			var roof_color := _mat(Color(0.18, 0.22, 0.24))
			_box(building, Vector3(width + 0.3, 0.45, depth + 0.3), Vector3(0, height / 2.0, 0), roof_color, "Roof")
			for floor_index in range(max(1, int(height / 3.5))):
				for window_index in range(max(1, int(width / 2.8))):
					var wx := -width / 2.0 + 1.3 + float(window_index) * 2.7
					var wy := -height / 2.0 + 2.0 + float(floor_index) * 3.4
					_box(building, Vector3(0.85, 1.15, 0.08), Vector3(wx, wy, depth / 2.0 + 0.05), _mat(Color(0.16, 0.31, 0.39), 0.25, 0.25), "Window")

func _build_roadside_props() -> void:
	var pole_mat := _mat(Color(0.18, 0.19, 0.18), 0.35)
	var sign_mat := _mat(Color(0.03, 0.36, 0.22))
	for z in range(-20, -int(ROAD_LENGTH), -42):
		for side in [-1.0, 1.0]:
			var x: float = float(side) * 12.0
			_cylinder(self, 0.11, 5.5, Vector3(x, 2.55, float(z)), pole_mat, Vector3.UP)
			_box(self, Vector3(2.7, 1.0, 0.14), Vector3(x, 4.7, float(z)), sign_mat, "LagosRoadSign")

func _make_car(color: Color, scale_factor := 1.0, is_player := false) -> Node3D:
	var car := Node3D.new()
	var body_mat := _mat(color, 0.62, 0.24)
	var glass_mat := _mat(Color(0.035, 0.075, 0.095), 0.42, 0.14)
	var rubber := _mat(Color(0.025, 0.028, 0.032), 0.0, 0.95)
	var chrome := _mat(Color(0.55, 0.61, 0.65), 0.8, 0.2)
	_box(car, Vector3(2.05, 0.62, 4.25) * scale_factor, Vector3(0, 0.78, 0), body_mat, "CarBody")
	_box(car, Vector3(1.55, 0.72, 2.0) * scale_factor, Vector3(0, 1.38, -0.25) * scale_factor, body_mat, "Cabin")
	_box(car, Vector3(1.42, 0.52, 0.055) * scale_factor, Vector3(0, 1.42, -0.79) * scale_factor, glass_mat, "FrontWindshield")
	_box(car, Vector3(1.42, 0.5, 0.055) * scale_factor, Vector3(0, 1.42, 1.27) * scale_factor, glass_mat, "RearWindow")
	for side in [-1.0, 1.0]:
		_box(car, Vector3(0.055, 0.48, 0.82) * scale_factor, Vector3(side * 0.79, 1.42, -0.24) * scale_factor, glass_mat, "SideWindow")
		for axle in [-1.0, 1.0]:
			var wheel := _cylinder(car, 0.43 * scale_factor, 0.28 * scale_factor, Vector3(side * 1.02, 0.48, axle * 1.35) * scale_factor, rubber)
			wheel.name = "Tyre"
			var rim := _cylinder(car, 0.22 * scale_factor, 0.295 * scale_factor, Vector3(side * 1.025, 0.48, axle * 1.35) * scale_factor, chrome)
			rim.name = "AlloyWheel"
		_box(car, Vector3(0.34, 0.18, 0.08) * scale_factor, Vector3(side * 0.68, 0.82, -2.14) * scale_factor, _mat(Color(1.0, 0.88, 0.55)), "Headlight")
		_box(car, Vector3(0.34, 0.18, 0.08) * scale_factor, Vector3(side * 0.68, 0.82, 2.14) * scale_factor, _mat(Color(0.85, 0.035, 0.025)), "TailLight")
	if is_player:
		_box(car, Vector3(1.4, 0.08, 0.16), Vector3(0, 1.78, -0.25), chrome, "RoofTrim")
	return car

func _build_player() -> void:
	player = _make_car(Color(0.025, 0.32, 0.82), 1.0, true)
	player.position = Vector3(0, 0, 7)
	add_child(player)

func _build_camera() -> void:
	camera = Camera3D.new()
	camera.current = true
	camera.fov = 72
	camera.position = Vector3(0, 5.2, 15.5)
	add_child(camera)

func _build_hud() -> void:
	var layer := CanvasLayer.new()
	add_child(layer)
	var panel := ColorRect.new()
	panel.color = Color(0.015, 0.025, 0.04, 0.82)
	panel.position = Vector2(0, 0)
	panel.size = Vector2(1280, 76)
	layer.add_child(panel)
	hud = Label.new()
	hud.position = Vector2(24, 14)
	hud.add_theme_font_size_override("font_size", 22)
	hud.add_theme_color_override("font_color", Color(0.95, 0.97, 1))
	layer.add_child(hud)
	speed_label = Label.new()
	speed_label.position = Vector2(1060, 10)
	speed_label.add_theme_font_size_override("font_size", 30)
	speed_label.add_theme_color_override("font_color", Color(0.2, 0.9, 1))
	layer.add_child(speed_label)
	nitro_bar = ProgressBar.new()
	nitro_bar.position = Vector2(24, 88)
	nitro_bar.size = Vector2(190, 18)
	nitro_bar.max_value = 100
	nitro_bar.show_percentage = false
	layer.add_child(nitro_bar)
	var nitro_text := Label.new()
	nitro_text.text = "NITRO"
	nitro_text.position = Vector2(222, 84)
	nitro_text.add_theme_color_override("font_color", Color(0.2, 0.9, 1))
	layer.add_child(nitro_text)
	message = Label.new()
	message.set_anchors_and_offsets_preset(Control.PRESET_CENTER)
	message.position = Vector2(-260, -65)
	message.size = Vector2(520, 140)
	message.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
	message.vertical_alignment = VERTICAL_ALIGNMENT_CENTER
	message.add_theme_font_size_override("font_size", 27)
	message.add_theme_color_override("font_color", Color(1.0, 0.82, 0.28))
	layer.add_child(message)
	var controls := Label.new()
	controls.text = "↑ ACCELERATE   ↓ BRAKE/REVERSE   ← → STEER   SPACE NITRO   C CAMERA   ESC PAUSE"
	controls.position = Vector2(220, 680)
	controls.add_theme_font_size_override("font_size", 15)
	controls.add_theme_color_override("font_color", Color(0.95, 0.95, 0.9))
	layer.add_child(controls)

func _show_start() -> void:
	message.text = "NAIJA DRIFT 3D\nPress ENTER to start racing"

func _input(event: InputEvent) -> void:
	if event is InputEventKey and event.pressed and not event.echo:
		if event.keycode == KEY_ENTER and not game_started:
			if game_over:
				_restart_race()
			game_started = true
			game_over = false
			is_paused = false
			message.text = ""
		elif event.keycode == KEY_C and game_started:
			camera_mode = (camera_mode + 1) % 2
		elif event.keycode in [KEY_ESCAPE, KEY_P] and game_started:
			is_paused = not is_paused
			message.text = "PAUSED\\nPress P or ESC to continue" if is_paused else ""


func _process(delta: float) -> void:
	if not game_started or game_over or is_paused:
		return
	var throttle := Input.is_action_pressed("accelerate")
	var braking := Input.is_action_pressed("brake")
	var boosting := Input.is_action_pressed("nitro") and nitro > 0.0 and speed > 12.0
	if throttle:
		speed = move_toward(speed, MAX_SPEED, 38.0 * delta)
	elif braking:
		if speed > 0.0:
			speed = move_toward(speed, 0.0, 62.0 * delta)
		else:
			speed = move_toward(speed, -18.0, 20.0 * delta)
	else:
		speed = move_toward(speed, 0.0, 8.0 * delta)
	if boosting:
		speed = move_toward(speed, NITRO_SPEED, 55.0 * delta)
		nitro = maxf(0.0, nitro - 30.0 * delta)
	else:
		nitro = minf(100.0, nitro + 8.0 * delta)
	var steering := Input.get_axis("steer_left", "steer_right")
	player.position.x += steering * (7.5 + speed * 0.045) * delta
	player.position.x = clampf(player.position.x, -7.2, 7.2)
	player.rotation.y = lerpf(player.rotation.y, -steering * 0.16, 5.0 * delta)
	player.position.z = 7.0
	distance += maxf(speed, 0.0) * delta
	_scroll_world(delta)
	score += int(maxf(speed, 0.0) * delta * 0.7)
	_update_traffic(delta)
	_update_pickups(delta)
	_update_camera(delta)
	_update_hud()

func _scroll_world(delta: float) -> void:
	var forward_motion := maxf(speed, 0.0) * delta
	for stripe in lane_markings:
		stripe.position.z += forward_motion * 0.92
		if stripe.position.z > 16.0:
			stripe.position.z -= ROAD_LENGTH
	for building in scenery:
		building.position.z += forward_motion * 0.38
		if building.position.z > 45.0:
			building.position.z -= ROAD_LENGTH

func _update_camera(delta: float) -> void:
	var target := Vector3(player.position.x * 0.55, 5.0, 16.5)
	if camera_mode == 1:
		target = Vector3(player.position.x, 1.55, 5.1)
		camera.fov = lerpf(camera.fov, 82.0, 3.0 * delta)
	else:
		camera.fov = lerpf(camera.fov, 72.0 + speed * 0.06, 2.0 * delta)
	camera.position = camera.position.lerp(target, 4.0 * delta)
	camera.look_at(Vector3(player.position.x * 0.25, 1.0, -10.0), Vector3.UP)

func _update_traffic(delta: float) -> void:
	spawn_clock -= delta
	if spawn_clock <= 0.0 and speed > 3.0:
		_spawn_traffic_car()
		spawn_clock = rng.randf_range(1.0, 1.8) * (1.0 - minf(distance / 12000.0, 0.28))
	for vehicle in traffic.duplicate():
		vehicle.position.z += (speed * 0.72 - float(vehicle.get_meta("traffic_speed"))) * delta
		if vehicle.position.z > 24.0:
			traffic.erase(vehicle)
			vehicle.queue_free()
			score += 25
		elif absf(vehicle.position.z - player.position.z) < 2.8 and absf(vehicle.position.x - player.position.x) < 1.75:
			_crash()
			vehicle.queue_free()
			traffic.erase(vehicle)

func _spawn_traffic_car() -> void:
	var lane_positions: Array[float] = [-5.7, -1.9, 1.9, 5.7]
	var lane_x: float = lane_positions[rng.randi_range(0, 3)]
	var colors := [Color(0.82, 0.08, 0.055), Color(0.9, 0.68, 0.08), Color(0.12, 0.5, 0.28), Color(0.75, 0.78, 0.8), Color(0.08, 0.24, 0.62)]
	var vehicle := _make_car(colors[rng.randi_range(0, colors.size()-1)], rng.randf_range(0.82, 1.12))
	vehicle.position = Vector3(lane_x, 0, -100.0)
	vehicle.set_meta("traffic_speed", rng.randf_range(12.0, 28.0))
	add_child(vehicle)
	traffic.append(vehicle)

func _update_pickups(delta: float) -> void:
	coin_clock -= delta
	if coin_clock <= 0.0:
		var coin := MeshInstance3D.new()
		var mesh := CylinderMesh.new()
		mesh.top_radius = 0.48
		mesh.bottom_radius = 0.48
		mesh.height = 0.12
		coin.mesh = mesh
		coin.material_override = _mat(Color(1.0, 0.68, 0.05), 0.7, 0.2)
		var coin_lanes: Array[float] = [-5.7, -1.9, 1.9, 5.7]
		coin.position = Vector3(coin_lanes[rng.randi_range(0, 3)], 1.1, -90.0)
		add_child(coin)
		pickups.append(coin)
		coin_clock = rng.randf_range(2.2, 3.8)
	for coin in pickups.duplicate():
		coin.position.z += speed * delta
		coin.rotate_y(4.0 * delta)
		if absf(coin.position.z - player.position.z) < 2.0 and absf(coin.position.x - player.position.x) < 1.8:
			coins += 1
			score += 100
			pickups.erase(coin)
			coin.queue_free()
		elif coin.position.z > 24.0:
			pickups.erase(coin)
			coin.queue_free()

func _restart_race() -> void:
	speed = 0.0
	distance = 0.0
	score = 0
	coins = 0
	nitro = 100.0
	lives = 3
	camera_mode = 0
	is_paused = false
	spawn_clock = 0.0
	coin_clock = 0.0
	for vehicle in traffic:
		vehicle.queue_free()
	traffic.clear()
	for coin in pickups:
		coin.queue_free()
	pickups.clear()
	player.position = Vector3(0, 0, 7)

func _crash() -> void:
	lives -= 1
	speed *= 0.35
	if lives <= 0:
		game_over = true
		message.text = "RACE OVER\nScore: %d   Coins: %d\nPress ENTER to restart" % [score, coins]
		game_started = false

func _update_hud() -> void:
	hud.text = "NAIJA DRIFT     SCORE %07d     DISTANCE %.1f km     COINS %d     LIVES %d" % [score, distance / 1000.0, coins, lives]
	speed_label.text = "%03d\nKM/H" % int(speed * 3.6)
	nitro_bar.value = nitro
