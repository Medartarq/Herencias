extends Node3D

const COLUMNAS := 5
const FILAS := 6
const ESPACIOS_BANCA := 9
const PASO_BANCA := 1.3
const ANCHO_ESPACIO_BANCA := 1.16
const ANCHO_HEXAGONO := 1.7320508
const PASO_FILA := 1.5
const CASILLA_INICIAL := Vector2i(3, 5)
const UMBRAL_ARRASTRE := 6.0
const FOV_BASE := 27.0

@export var tile_mesh: CylinderMesh
@export var modelo_loseta: PackedScene
@export var modelo_banca: PackedScene

@onready var camara: Camera3D = $Camara
@onready var casillas: Node3D = $Casillas
@onready var banca: Node3D = $Banca
@onready var estado: Label = $Interfaz/Estado
@onready var ficha: MeshInstance3D = $Ficha

var seleccion: MeshInstance3D
var casilla_ficha: MeshInstance3D
var moviendo_ficha := false
var pulsacion_ficha := false
var arrastrando_ficha := false
var inicio_pulsacion := Vector2.ZERO
var material_seleccion_loseta: StandardMaterial3D
var material_seleccion_banca: StandardMaterial3D


func _ready() -> void:
	camara.look_at(global_position + Vector3(0, -0.10, 1.22), Vector3.UP)
	get_viewport().size_changed.connect(_ajustar_camara)
	_ajustar_camara()

	var centro_x := (COLUMNAS - 0.5) * ANCHO_HEXAGONO / 2.0
	var centro_z := (FILAS - 1) * PASO_FILA / 2.0
	var malla_loseta := _malla_importada(modelo_loseta)
	material_seleccion_loseta = _material_seleccionado(malla_loseta)
	var escala_loseta := 0.78
	var nivel_loseta := tile_mesh.height / 2.0 - malla_loseta.get_aabb().end.y * escala_loseta
	for fila in range(FILAS):
		for columna in range(COLUMNAS):
			var casilla := MeshInstance3D.new()
			casilla.name = "Casilla_%d_%d" % [fila + 1, columna + 1]
			casilla.mesh = malla_loseta
			casilla.scale.y = escala_loseta
			casilla.rotation.y = ((columna * 5 + fila * 3) % 6) * TAU / 6.0
			casilla.position = Vector3(
				(columna + ((fila + 1) % 2) * 0.5) * ANCHO_HEXAGONO - centro_x,
				nivel_loseta,
				fila * PASO_FILA - centro_z
			)
			var coordenadas := Vector2i(columna + 1, fila + 1)
			casilla.set_meta("coordenadas", coordenadas)
			casillas.add_child(casilla)
			if coordenadas == CASILLA_INICIAL:
				_colocar_ficha(casilla)

	var malla_banca := _malla_importada(modelo_banca)
	material_seleccion_banca = _material_seleccionado(malla_banca)
	var nivel_banca := tile_mesh.height / 2.0 - malla_banca.get_aabb().end.y
	for indice in range(ESPACIOS_BANCA):
		var espacio := MeshInstance3D.new()
		espacio.name = "Espacio_%d" % (indice + 1)
		espacio.mesh = malla_banca
		espacio.rotation.y = (indice % 4) * TAU / 4.0
		espacio.position = Vector3(
			(indice - (ESPACIOS_BANCA - 1) / 2.0) * PASO_BANCA,
			nivel_banca,
			centro_z + 2.18
		)
		espacio.set_meta("espacio_banca", indice + 1)
		banca.add_child(espacio)


func _malla_importada(modelo: PackedScene) -> Mesh:
	var escena := modelo.instantiate()
	var instancia := escena as MeshInstance3D
	if instancia == null:
		instancia = escena.find_children("*", "MeshInstance3D", true, false)[0] as MeshInstance3D
	var malla := instancia.mesh
	escena.free()
	return malla


func _material_seleccionado(malla: Mesh) -> StandardMaterial3D:
	var material := malla.surface_get_material(1).duplicate() as StandardMaterial3D
	material.albedo_color = Color("#ffe1a2")
	material.emission_enabled = true
	material.emission = Color("#eaae55")
	material.emission_energy_multiplier = 0.23
	return material


func _colocar_ficha(casilla: MeshInstance3D) -> void:
	casilla_ficha = casilla
	var altura_ficha := ficha.mesh.get_aabb().size.y
	ficha.global_position = Vector3(
		casilla.global_position.x,
		global_position.y + (tile_mesh.height + altura_ficha) / 2.0,
		casilla.global_position.z
	)


func _es_lado_local(casilla: MeshInstance3D) -> bool:
	if casilla.get_parent() == banca:
		return true
	var coordenadas: Vector2i = casilla.get_meta("coordenadas")
	return coordenadas.y > FILAS / 2.0


func _ajustar_camara() -> void:
	var pantalla := get_viewport().get_visible_rect().size
	var aspecto := pantalla.x / maxf(1.0, pantalla.y)
	var factor := maxf(1.0, (16.0 / 9.0) / maxf(0.01, aspecto))
	camara.fov = rad_to_deg(2.0 * atan(tan(deg_to_rad(FOV_BASE / 2.0)) * factor))


func _unhandled_input(evento: InputEvent) -> void:
	if evento is InputEventMouseMotion and pulsacion_ficha:
		if not arrastrando_ficha and evento.position.distance_to(inicio_pulsacion) >= UMBRAL_ARRASTRE:
			arrastrando_ficha = true
			_actualizar_seleccion(casilla_ficha, "Suelta la ficha en tu lado o en la banca")
		if arrastrando_ficha:
			var impacto: Variant = _proyectar_al_tablero(evento.position)
			if impacto != null:
				ficha.global_position = impacto + Vector3.UP * ficha.mesh.get_aabb().size.y / 2.0

	if evento is InputEventMouseButton and evento.button_index == MOUSE_BUTTON_LEFT:
		var casilla := _casilla_en_pantalla(evento.position)
		if evento.pressed:
			pulsacion_ficha = casilla == casilla_ficha
			inicio_pulsacion = evento.position
			if not pulsacion_ficha:
				_seleccionar_casilla(casilla)
		elif pulsacion_ficha:
			if arrastrando_ficha:
				_soltar_ficha(casilla)
			else:
				_seleccionar_casilla(casilla_ficha)
			pulsacion_ficha = false
			arrastrando_ficha = false


func _soltar_ficha(destino: MeshInstance3D) -> void:
	moviendo_ficha = false
	if destino == null or destino == casilla_ficha or not _es_lado_local(destino):
		_colocar_ficha(casilla_ficha)
		_actualizar_seleccion(casilla_ficha, "Movimiento cancelado")
		return
	_colocar_ficha(destino)
	_actualizar_seleccion(destino, "Ficha movida · " + _texto_casilla(destino))


func _proyectar_al_tablero(pantalla: Vector2) -> Variant:
	var origen := camara.project_ray_origin(pantalla)
	var direccion := camara.project_ray_normal(pantalla)
	var plano := Plane(Vector3.UP, global_position.y + tile_mesh.height / 2.0)
	return plano.intersects_ray(origen, direccion)


func _casilla_en_pantalla(pantalla: Vector2) -> MeshInstance3D:
	var impacto: Variant = _proyectar_al_tablero(pantalla)
	if impacto == null:
		return null
	var punto: Vector3 = impacto
	var radio := tile_mesh.top_radius
	for nodo in casillas.get_children():
		var casilla := nodo as MeshInstance3D
		var diferencia := punto - casilla.global_position
		var x := absf(diferencia.x)
		var z := absf(diferencia.z)
		if x <= ANCHO_HEXAGONO * radio / 2.0 and z + x / ANCHO_HEXAGONO <= radio:
			return casilla
	for nodo in banca.get_children():
		var espacio := nodo as MeshInstance3D
		var diferencia := punto - espacio.global_position
		if absf(diferencia.x) <= ANCHO_ESPACIO_BANCA / 2.0 and absf(diferencia.z) <= ANCHO_ESPACIO_BANCA / 2.0:
			return espacio
	return null


func _seleccionar_casilla(nueva: MeshInstance3D) -> void:
	if moviendo_ficha:
		if nueva == null or nueva == casilla_ficha:
			_actualizar_seleccion(casilla_ficha, "Movimiento cancelado")
		elif not _es_lado_local(nueva):
			estado.text = "Elige una casilla de tu lado o de la banca"
			return
		else:
			_colocar_ficha(nueva)
			_actualizar_seleccion(nueva, "Ficha movida · " + _texto_casilla(nueva))
		moviendo_ficha = false
		return

	if nueva == casilla_ficha:
		moviendo_ficha = true
		_actualizar_seleccion(nueva, "Elige una casilla libre de tu lado o de la banca")
	elif nueva != null:
		_actualizar_seleccion(nueva, _texto_casilla(nueva))
	else:
		_actualizar_seleccion(null, "Arrastra la ficha o haz clic para moverla")


func _actualizar_seleccion(casilla: MeshInstance3D, mensaje: String) -> void:
	if seleccion != null:
		seleccion.set_surface_override_material(1, null)
	seleccion = casilla
	if seleccion != null:
		var material := material_seleccion_banca if seleccion.get_parent() == banca else material_seleccion_loseta
		seleccion.set_surface_override_material(1, material)
	estado.text = mensaje


func _texto_casilla(casilla: MeshInstance3D) -> String:
	if casilla.get_parent() == banca:
		return "Banca · Espacio %d" % casilla.get_meta("espacio_banca")
	var coordenadas: Vector2i = casilla.get_meta("coordenadas")
	return "Fila %d · Columna %d" % [coordenadas.y, coordenadas.x]
