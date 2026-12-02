extends Node3D

const NIVEL_PISO := -0.36
const SEMILLA_PIEDRA := 84

@export var modelo_adoquin: PackedScene
var malla_adoquin: Mesh


func _ready() -> void:
	var escena := modelo_adoquin.instantiate()
	var instancia := escena.find_children("*", "MeshInstance3D", true, false)[0] as MeshInstance3D
	malla_adoquin = instancia.mesh
	escena.free()
	var piedra := [_material("#8e7966"), _material("#9c8773"), _material("#a38c76")]
	var remate := _material("#ad9781")
	_crear_pavimento()
	_crear_base_flotante()
	_crear_laderas()
	_crear_muro(Vector3(0, NIVEL_PISO, -5.75), 23, piedra, remate)
	for lado in [-1, 1]:
		var muro := Node3D.new()
		muro.position = Vector3(lado * 7.5, 0, -0.42)
		muro.rotation.y = PI / 2.0
		add_child(muro)
		_crear_muro(Vector3(0, NIVEL_PISO, 0), 17, piedra, remate, muro)
	_crear_banderines()
	_crear_telar(Vector3(-6.89, 0.88, -3.87), PI / 2.0, 1.06)
	_crear_telar(Vector3(7.09, 0.60, 0.78), -PI / 2.0, 1.08)


func _crear_pavimento() -> void:
	const COLUMNAS := 38
	const FILAS := 32
	const PASO := Vector2(0.448, 0.407)
	var material := _material("#ffffff")
	material.vertex_color_use_as_albedo = true
	var piedra := malla_adoquin.surface_get_material(0) as StandardMaterial3D
	material.normal_enabled = true
	material.normal_texture = piedra.normal_texture
	material.normal_scale = 0.42

	var piezas := MultiMesh.new()
	piezas.transform_format = MultiMesh.TRANSFORM_3D
	piezas.use_colors = true
	piezas.mesh = malla_adoquin
	piezas.instance_count = COLUMNAS * FILAS
	var aleatorio := RandomNumberGenerator.new()
	aleatorio.seed = SEMILLA_PIEDRA
	var tono := Color("#ae947d")
	for fila in range(FILAS):
		for columna in range(COLUMNAS):
			var indice := fila * COLUMNAS + columna
			var x := (columna - (COLUMNAS - 1) / 2.0 + ((fila % 2) - 0.5) * 0.5) * PASO.x
			var z := (fila - (FILAS - 1) / 2.0) * PASO.y + 0.15
			var centro := Vector3(x, NIVEL_PISO - 0.12, z)
			var escala := Vector3(PASO.x - 0.007, 0.12, PASO.y - 0.007)
			var forma := Basis.IDENTITY.scaled(escala)
			if (fila + columna) % 2 == 0:
				forma = forma.rotated(Vector3.UP, PI)
			piezas.set_instance_transform(indice, Transform3D(forma, centro))
			piezas.set_instance_color(indice, tono.lerp(Color("#847463"), aleatorio.randf_range(0, 0.44)))
	var pavimento := MultiMeshInstance3D.new()
	pavimento.name = "Adoquines"
	pavimento.multimesh = piezas
	pavimento.material_override = material
	pavimento.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	add_child(pavimento)


func _crear_base_flotante() -> void:
	var base := Node3D.new()
	base.name = "IslaFlotante"
	base.position = Vector3(0, NIVEL_PISO - 0.035, 0.15)
	base.scale = Vector3(17.45, 1, 13.12)
	add_child(base)

	var roca := CylinderMesh.new()
	roca.top_radius = sqrt(0.5)
	roca.bottom_radius = 0.46
	roca.height = 1.45
	roca.radial_segments = 4
	roca.rings = 0
	roca.material = _material("#555c57")
	var volumen := MeshInstance3D.new()
	volumen.mesh = roca
	volumen.rotation.y = PI / 4.0
	volumen.position.y = -0.80 - roca.height / 2.0
	base.add_child(volumen)

	var cornisa := BoxMesh.new()
	cornisa.size = Vector3(1, 0.81, 1)
	cornisa.material = _material("#978371")
	var borde := MeshInstance3D.new()
	borde.name = "CorteDeRoca"
	borde.mesh = cornisa
	borde.position.y = -0.40
	base.add_child(borde)


func _crear_laderas() -> void:
	var roca := _material("#6d695a")
	var estrato := _material("#5c655d")
	var vegetacion := SphereMesh.new()
	vegetacion.radial_segments = 8
	vegetacion.rings = 4
	var hojas := [_material("#63694b"), _material("#758058"), _material("#535f47")]
	var aleatorio := RandomNumberGenerator.new()
	aleatorio.seed = SEMILLA_PIEDRA
	for lado in [-1, 1]:
		for tramo in range(7):
			var z := -5.8 + tramo * 1.84
			var saliente := aleatorio.randf_range(0.0, 0.5)
			var x := float(lado) * (8.18 + saliente)
			var altura := aleatorio.randf_range(0.85, 1.36)
			var bloque := _agregar_ladera(malla_adoquin, Vector3(x, -altura - 0.51, z),
				Vector3(2.05, altura, 2.02), roca)
			bloque.rotation.y = lado * aleatorio.randf_range(-0.30, 0.30)
			var repisa := _agregar_ladera(malla_adoquin, Vector3(lado * (7.96 + saliente), -2.72, z + 0.28),
				Vector3(2.45, 1.10, 2.28), estrato)
			repisa.rotation.y = -bloque.rotation.y
			if tramo % 3 != 1:
				var follaje := _agregar_ladera(vegetacion, Vector3(lado * (8.13 + saliente), -0.42, z + 0.22),
					Vector3(0.93, 0.58, 0.84), hojas[tramo % hojas.size()])
				follaje.rotation.y = aleatorio.randf_range(0, TAU)


func _agregar_ladera(malla: Mesh, centro: Vector3, escala: Vector3, material: Material) -> MeshInstance3D:
	var pieza := MeshInstance3D.new()
	pieza.mesh = malla
	pieza.position = centro
	pieza.scale = escala
	pieza.material_override = material
	add_child(pieza)
	return pieza


func _crear_muro(origen: Vector3, cantidad: int, piedra: Array, remate: Material, padre: Node3D = self) -> void:
	const PASO := 0.68
	for hilada in range(3):
		var altura := 0.18 if hilada == 2 else 0.25
		var cantidad_hilada := cantidad - hilada % 2
		for indice in range(cantidad_hilada):
			var x := (indice - (cantidad_hilada - 1) / 2.0) * PASO
			var sillar := MeshInstance3D.new()
			sillar.mesh = malla_adoquin
			sillar.material_override = remate if hilada == 2 else piedra[(indice * 2 + hilada) % piedra.size()]
			sillar.position = origen + Vector3(x, hilada * 0.24, 0)
			sillar.scale = Vector3(PASO + 0.025, altura, 0.66 if hilada == 2 else 0.54)
			padre.add_child(sillar)


func _crear_banderines() -> void:
	var madera := _material("#64472f")
	var colores := [_material("#a44c42"), _material("#b98b45"), _material("#577e86")]
	const INICIO := -4.8
	const PASO := 0.88
	const ALTURA := 1.54
	const FONDO := -5.52
	for extremo in [INICIO, INICIO + PASO * 10.0]:
		_caja(Vector3(extremo, 0.66, FONDO), Vector3(0.11, 1.80, 0.11), madera)
	for indice in range(10):
		var x := INICIO + PASO * (indice + 0.5)
		var y := ALTURA - sin((indice + 0.5) * PI / 10.0) * 0.28
		var cuerda := _caja(Vector3(x, y, FONDO), Vector3(PASO + 0.01, 0.025, 0.025), madera)
		cuerda.rotation.z = atan(-cos((indice + 0.5) * PI / 10.0) * 0.10)
		_caja(Vector3(x, y - 0.16, FONDO), Vector3(0.58, 0.32, 0.026), colores[indice % colores.size()])


func _crear_telar(centro: Vector3, giro: float, escala: float) -> void:
	var telar := Node3D.new()
	telar.position = centro
	telar.rotation.y = giro
	telar.scale = Vector3.ONE * escala
	add_child(telar)
	var rojo := _material("#813e32")
	var oro := _material("#c09251")
	var crudo := _material("#cdb490")
	_caja(Vector3(0, 0, 0), Vector3(0.96, 1.45, 0.06), rojo, telar)
	for lado in [-1, 1]:
		_caja(Vector3(lado * 0.38, 0, 0.035), Vector3(0.075, 1.45, 0.03), oro, telar)
	for indice in range(3):
		var rombo := _caja(Vector3(0, (indice - 1) * 0.36, 0.04), Vector3(0.20, 0.20, 0.035), crudo, telar)
		rombo.rotation.z = PI / 4.0
	_caja(Vector3(0, 0.72, 0.04), Vector3(1.10, 0.07, 0.09), oro, telar)


func _material(color: String) -> StandardMaterial3D:
	var material := StandardMaterial3D.new()
	material.albedo_color = Color(color)
	material.roughness = 0.95
	return material


func _caja(centro: Vector3, medida: Vector3, material: Material, padre: Node3D = self) -> MeshInstance3D:
	var malla := BoxMesh.new()
	malla.size = medida
	malla.material = material
	var pieza := MeshInstance3D.new()
	pieza.mesh = malla
	pieza.position = centro
	padre.add_child(pieza)
	return pieza
