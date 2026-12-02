"""Modelos modulares para la plaza de Herederos."""

from math import cos, pi, sin
from pathlib import Path

import bpy


RAIZ = Path(__file__).resolve().parent.parent
DESTINO = RAIZ / "herederos" / "arte"


def material(nombre, rgb, metal=0.0):
    recurso = bpy.data.materials.new(nombre)
    recurso.use_nodes = True
    recurso.diffuse_color = (*rgb, 1)
    superficie = recurso.node_tree.nodes.get("Principled BSDF")
    superficie.inputs["Base Color"].default_value = (*rgb, 1)
    superficie.inputs["Roughness"].default_value = 0.42 if metal else 0.87
    superficie.inputs["Metallic"].default_value = metal
    return recurso


def objeto(nombre, vertices, caras, acabado, bisel=0.0):
    malla = bpy.data.meshes.new(nombre)
    malla.from_pydata(vertices, [], caras)
    malla.update()
    pieza = bpy.data.objects.new(nombre, malla)
    bpy.context.collection.objects.link(pieza)
    pieza.data.materials.append(acabado)
    if bisel:
        modificador = pieza.modifiers.new("Aristas desgastadas", "BEVEL")
        modificador.width = bisel
        modificador.segments = 2
    return pieza


def prisma(nombre, contorno, frente, fondo, acabado, bisel=0.018):
    # El contorno se especifica en X/Z en sentido antihorario.
    n = len(contorno)
    vertices = [(x, y, z) for y in (frente, fondo) for x, z in contorno]
    caras = [tuple(range(n)), tuple(reversed(range(n, 2 * n)))]
    for i in range(n):
        j = (i + 1) % n
        caras.append((j, i, i + n, j + n))
    return objeto(nombre, vertices, caras, acabado, bisel)


def bloque(nombre, x, y, z, ancho, fondo, alto, acabado, bisel=0.024):
    x0, x1 = x - ancho / 2, x + ancho / 2
    return prisma(nombre, [(x0, z), (x1, z), (x1, z + alto), (x0, z + alto)],
                  y - fondo / 2, y + fondo / 2, acabado, bisel)


def exportar(nombre, coleccion):
    bpy.ops.object.select_all(action="DESELECT")
    copias = []
    evaluador = bpy.context.evaluated_depsgraph_get()
    for pieza in coleccion.objects:
        evaluada = pieza.evaluated_get(evaluador)
        malla = bpy.data.meshes.new_from_object(evaluada, depsgraph=evaluador)
        copia = bpy.data.objects.new(nombre, malla)
        bpy.context.collection.objects.link(copia)
        copia.matrix_world = pieza.matrix_world
        copia.select_set(True)
        copias.append(copia)
    bpy.context.view_layer.objects.active = copias[0]
    bpy.ops.object.join()
    modelo = bpy.context.object
    modelo.name = nombre
    bpy.ops.export_scene.gltf(filepath=str(DESTINO / f"{nombre}.glb"),
                             export_format="GLB", use_selection=True)
    bpy.data.objects.remove(modelo, do_unlink=True)


def trasladar_a(coleccion, piezas):
    for pieza in piezas:
        for origen in list(pieza.users_collection):
            origen.objects.unlink(pieza)
        coleccion.objects.link(pieza)


def torno(nombre, centro, perfil, acabado, segmentos=24):
    x, y, z = centro
    vertices = [(x + radio * cos(i * 2 * pi / segmentos),
                 y + radio * sin(i * 2 * pi / segmentos), z + altura)
                for radio, altura in perfil for i in range(segmentos)]
    caras = []
    for nivel in range(len(perfil)):
        inicio = nivel * segmentos
        siguiente = ((nivel + 1) % len(perfil)) * segmentos
        for i in range(segmentos):
            j = (i + 1) % segmentos
            caras.append((inicio + i, inicio + j, siguiente + j, siguiente + i))
    pieza = objeto(nombre, vertices, caras, acabado)
    for cara in pieza.data.polygons:
        cara.use_smooth = True
    return pieza


def ovalo(nombre, posicion, escala, acabado):
    bpy.ops.mesh.primitive_ico_sphere_add(subdivisions=2, radius=1, location=posicion)
    pieza = bpy.context.object
    pieza.name = nombre
    pieza.scale = escala
    pieza.data.materials.append(acabado)
    return pieza


def cuerda(nombre, inicio, fin, radio, acabado):
    from mathutils import Vector

    direccion = Vector(fin) - Vector(inicio)
    bpy.ops.mesh.primitive_cylinder_add(vertices=6, radius=radio, depth=direccion.length,
                                       location=Vector(inicio) + direccion / 2)
    pieza = bpy.context.object
    pieza.name = nombre
    pieza.rotation_euler = direccion.to_track_quat("Z", "Y").to_euler()
    pieza.data.materials.append(acabado)


def banco_con_manta(centro_y, frente):
    bloque("Banco de piedra", -frente * 0.12, centro_y, 0, 1.02, 1.92, 0.36, piedras[2], 0.047)
    bloque("Asiento", -frente * 0.09, centro_y, 0.35, 1.06, 1.98, 0.12, piedras[1], 0.038)
    # Bandas de color sobre una manta que cae hacia el pasillo.
    franjas = [(0.05, ocre), (0.07, azul), (0.15, rojo), (0.055, crudo),
               (0.14, rojo), (0.055, crudo), (0.15, rojo), (0.07, azul), (0.05, ocre)]
    y = centro_y - 0.345
    for ancho, acabado in franjas:
        perfil = [(-frente * 0.32, 0.481), (frente * 0.39, 0.481),
                  (frente * 0.465, 0.439), (frente * 0.482, 0.227),
                  (frente * 0.46, 0.227), (frente * 0.44, 0.431),
                  (frente * 0.38, 0.466), (-frente * 0.32, 0.466)]
        if frente > 0:
            perfil.reverse()
        prisma("Franja de manta", perfil, y, y + ancho, acabado, 0)
        y += ancho
    for indice in range(5):
        y = centro_y + (indice - 2) * 0.103
        rombo = bloque("Motivo tejido", frente * 0.12, y, 0.482, 0.069, 0.069, 0.003, ocre, 0)
        for vertice in rombo.data.vertices:
            dx, dy = vertice.co.x - frente * 0.12, vertice.co.y - y
            vertice.co.x = frente * 0.12 + (dx - dy) * 0.7071
            vertice.co.y = y + (dx + dy) * 0.7071


bpy.ops.wm.read_factory_settings(use_empty=True)
escena = bpy.context.scene
escena.unit_settings.system = "METRIC"
adobe = material("Enlucido de adobe", (0.55, 0.34, 0.22))
adobe_oscuro = material("Zócalo de barro", (0.36, 0.17, 0.095))
madera = material("Madera oscura", (0.16, 0.078, 0.039))
piedras = [material(f"Piedra {i + 1}", color) for i, color in enumerate([
    (0.52, 0.39, 0.27), (0.61, 0.48, 0.35), (0.48, 0.37, 0.28)
])]
tejas = [material(f"Terracota {i + 1}", color) for i, color in enumerate([
    (0.39, 0.135, 0.074), (0.50, 0.20, 0.113), (0.43, 0.16, 0.087)
])]
bronce = material("Bronce de campana", (0.63, 0.37, 0.13), metal=0.64)

fachada = bpy.data.collections.new("Fachada de adobe")
escena.collection.children.link(fachada)
bloque("Cuerpo", 0, 0.48, 0, 3.18, 0.94, 2.04, adobe)
bloque("Zócalo", 0, 0.39, 0.015, 3.20, 0.90, 0.35, adobe_oscuro)
puerta = [(-0.43, 0.07), (0.43, 0.07)]
puerta += [(0.43 * cos(i * pi / 8), 1.08 + 0.43 * sin(i * pi / 8)) for i in range(9)]
prisma("Puerta arqueada", [(x - 0.45, z) for x, z in puerta], -0.105, -0.035, madera)
for lado in (-1, 1):
    for hilada in range(3):
        bloque("Jamba", -0.45 + lado * 0.49, -0.055, 0.06 + hilada * 0.34,
               0.15, 0.20, 0.33, piedras[hilada])
for i in range(7):
    a, b = i * pi / 7 + 0.018, (i + 1) * pi / 7 - 0.018
    dovela = [(radio * cos(angulo) - 0.45, 1.08 + radio * sin(angulo))
              for radio, angulo in [(0.43, a), (0.58, a), (0.58, b), (0.43, b)]]
    prisma("Dovela de entrada", dovela, -0.16, 0.045, piedras[i % 3])
bloque("Umbral", -0.45, -0.18, 0, 1.16, 0.48, 0.12, piedras[2])
bloque("Alero", 0, 0.46, 2.02, 3.48, 1.28, 0.12, madera)

for fila in range(5):
    for columna in range(12):
        x = (columna - 5.5) * 0.284
        y = -0.24 + fila * 0.263
        z = 2.10 + fila * 0.063
        contorno = [(x + 0.137 * cos(i * pi / 6), z + 0.078 * sin(i * pi / 6))
                    for i in range(7)]
        prisma("Teja curva", contorno, y, y + 0.285, tejas[(fila + 2 * columna) % 3], 0.008)
trasladar_a(fachada, list(escena.objects))
exportar("fachada_adobe", fachada)

arco = bpy.data.collections.new("Arco y campana")
escena.collection.children.link(arco)
for lado in (-1, 1):
    x = lado * 0.92
    bloque("Pedestal", x, 0, 0, 0.60, 0.71, 0.21, piedras[2], 0.036)
    for i in range(4):
        bloque("Sillar", x, 0, 0.215 + i * 0.33, 0.43 + (i % 2) * 0.025,
               0.53, 0.321, piedras[(i + lado) % 3], 0.031)
    bloque("Imposta", x, 0, 1.48, 0.54, 0.62, 0.16, piedras[1])
for i in range(11):
    a, b = i * pi / 11 + 0.012, (i + 1) * pi / 11 - 0.012
    contorno = [(r * cos(t), 1.60 + r * sin(t))
                for r, t in [(0.71, a), (1.14, a), (1.14, b), (0.71, b)]]
    prisma("Dovela de piedra", contorno, -0.285, 0.285, piedras[i % 3], 0.027)
bloque("Travesaño", 0, 0.06, 1.82, 1.55, 0.14, 0.12, madera)
bloque("Enganche", 0, 0.03, 1.67, 0.065, 0.065, 0.20, bronce, 0.012)
perfil = [(0.065, 1.73), (0.13, 1.70), (0.18, 1.62), (0.21, 1.47),
          (0.29, 1.34), (0.30, 1.30), (0.245, 1.30), (0.20, 1.38),
          (0.15, 1.52), (0.065, 1.62)]
segmentos = 24
vertices = [(r * cos(i * 2 * pi / segmentos), r * sin(i * 2 * pi / segmentos), z)
            for r, z in perfil for i in range(segmentos)]
caras = []
for nivel in range(len(perfil)):
    inferior = ((nivel + 1) % len(perfil)) * segmentos
    superior = nivel * segmentos
    for i in range(segmentos):
        j = (i + 1) % segmentos
        caras.append((superior + j, superior + i, inferior + i, inferior + j))
campana = objeto("Campana de bronce", vertices, caras, bronce)
for cara in campana.data.polygons:
    cara.use_smooth = True
bpy.ops.mesh.primitive_uv_sphere_add(segments=12, ring_count=8, radius=0.055, location=(0, 0, 1.27))
bpy.context.object.name = "Badajo"
bpy.context.object.data.materials.append(bronce)
trasladar_a(arco, [pieza for pieza in escena.objects if pieza.name not in fachada.objects])
exportar("arco_campana", arco)

barro = material("Cerámica de terracota", (0.43, 0.165, 0.078))
crudo = material("Hilo y engobe claro", (0.76, 0.56, 0.33))
rojo = material("Tejido granate", (0.43, 0.048, 0.055))
azul = material("Tejido azul", (0.049, 0.20, 0.24))
ocre = material("Tejido ocre", (0.68, 0.33, 0.076))
tierra = material("Tierra de maceta", (0.086, 0.056, 0.036))
hoja = material("Hojas de plaza", (0.26, 0.35, 0.08))
flor = material("Pétalo carmín", (0.67, 0.17, 0.28))
caña = material("Caña pulida", (0.62, 0.36, 0.13))
cuero = material("Cuero del tambor", (0.70, 0.49, 0.25))

izquierda = bpy.data.collections.new("Lateral · cerámica y tejido")
escena.collection.children.link(izquierda)
existentes = set(escena.objects)
banco_con_manta(0.10, 1)
for x, y, escala in [(0.37, 2.02, 1.15), (-0.08, -2.22, 1.29)]:
    centro = (x, y, 0)
    perfil_vasija = [(0.04, 0.02), (0.19, 0.02), (0.235, 0.10), (0.29, 0.24),
                     (0.305, 0.39), (0.27, 0.53), (0.238, 0.55), (0.257, 0.59),
                     (0.253, 0.628), (0.209, 0.628), (0.20, 0.55), (0.205, 0.17),
                     (0.04, 0.12)]
    torno("Vasija con boca hueca", centro, [(r * escala, z * escala) for r, z in perfil_vasija], barro)
    torno("Engobe de la vasija", centro, [(0.303 * escala, 0.38 * escala),
          (0.307 * escala, 0.38 * escala), (0.306 * escala, 0.398 * escala),
          (0.302 * escala, 0.398 * escala)], crudo)

centro_maceta = (-0.08, -2.22, 0.75)
ovalo("Tierra", centro_maceta, (0.245, 0.245, 0.07), tierra)
for i in range(7):
    angulo = i * 2 * pi / 7
    dx, dy = cos(angulo) * 0.27, sin(angulo) * 0.27
    x, y = centro_maceta[0] + dx, centro_maceta[1] + dy
    altura = 1.05 + (i % 3) * 0.13
    cuerda("Tallo", centro_maceta, (x, y, altura), 0.014, hoja)
    verde = ovalo("Hoja", (centro_maceta[0] + dx * 0.82, centro_maceta[1] + dy * 0.82, 0.94),
                  (0.13, 0.051, 0.027), hoja)
    verde.rotation_euler.z = angulo
    for petalo in range(5):
        t = petalo * 2 * pi / 5
        ovalo("Pétalo", (x + cos(t) * 0.061, y + sin(t) * 0.061, altura),
              (0.056, 0.047, 0.028), flor)
    ovalo("Centro de flor", (x, y, altura + 0.023), (0.040, 0.040, 0.022), ocre)
trasladar_a(izquierda, [pieza for pieza in escena.objects if pieza not in existentes])
exportar("lateral_ceramica", izquierda)

derecha = bpy.data.collections.new("Lateral · instrumentos")
escena.collection.children.link(derecha)
existentes = set(escena.objects)
banco_con_manta(-0.23, -1)
centro_tambor = (0.0, 0.39, 0.46)
torno("Caja del tambor", centro_tambor, [(0.01, 0), (0.27, 0), (0.29, 0.08),
      (0.30, 0.48), (0.28, 0.56), (0.01, 0.56)], madera)
torno("Parche de cuero", centro_tambor, [(0.015, 0.548), (0.29, 0.548),
      (0.298, 0.564), (0.276, 0.586), (0.015, 0.586)], cuero)
bpy.ops.mesh.primitive_cylinder_add(vertices=32, radius=0.272, depth=0.016,
                                    location=(0, 0.39, 1.043))
bpy.context.object.name = "Superficie tensada del tambor"
bpy.context.object.data.materials.append(cuero)
for i in range(10):
    a = i * 2 * pi / 10
    b = a + pi / 10
    cuerda("Cordaje del tambor",
           (0.30 * cos(a), 0.39 + 0.30 * sin(a), 0.98),
           (0.29 * cos(b), 0.39 + 0.29 * sin(b), 0.52), 0.014, crudo)
    cuerda("Cordaje del tambor",
           (0.29 * cos(b), 0.39 + 0.29 * sin(b), 0.52),
           (0.30 * cos(a + pi / 5), 0.39 + 0.30 * sin(a + pi / 5), 0.98), 0.014, crudo)
for i in range(7):
    x = (i - 3) * 0.073
    altura = 0.39 + i * 0.049
    tubo = torno("Tubo de zampoña", (0, 0, 0), [(0.006, 0), (0.032, 0), (0.032, altura),
                 (0.024, altura), (0.024, altura - 0.060), (0.006, altura - 0.060)], caña, 12)
    tubo.location = (x, -1.00, 0.47)
    tubo.rotation_euler.x = -0.60
for altura in (0.60, 0.73):
    y = -1.00 + (altura - 0.47) * 0.68
    bloque("Amarre de zampoña", 0, y, altura, 0.51, 0.081, 0.034, rojo)
trasladar_a(derecha, [pieza for pieza in escena.objects if pieza not in existentes])
exportar("lateral_instrumentos", derecha)

for pieza in arco.objects:
    pieza.location.x += 4.0
for pieza in izquierda.objects:
    pieza.location.x -= 3.7
for pieza in derecha.objects:
    pieza.location.x += 6.4
bpy.context.preferences.filepaths.save_version = 0
bpy.ops.wm.save_as_mainfile(filepath=str(RAIZ / "Arte" / "arquitectura_plaza.blend"))
