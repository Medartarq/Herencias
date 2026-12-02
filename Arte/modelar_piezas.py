"""Genera las piezas editables y sus exportaciones para Herederos."""

from math import cos, pi, sin, sqrt
from pathlib import Path
from random import Random

import bpy
from mathutils import noise, Vector


RAIZ = Path(__file__).resolve().parent.parent
EXPORTACION = RAIZ / "herederos" / "arte"
EXPORTACION.mkdir(exist_ok=True)


def material_piedra(nombre, color):
    material = bpy.data.materials.new(nombre)
    material.use_nodes = True
    nodos = material.node_tree.nodes
    piedra = nodos.get("Principled BSDF")
    piedra.inputs["Roughness"].default_value = 0.93
    dimension = 256
    imagen = bpy.data.images.new(nombre, width=dimension, height=dimension, alpha=False)
    pixeles = []
    alturas = []
    for fila in range(dimension):
        for columna in range(dimension):
            punto = Vector((columna / dimension, fila / dimension, 0.7))
            ondulacion = noise.noise(punto * 12)
            veta = noise.noise(Vector((punto.x * 22, punto.y * 46 + ondulacion * 1.4, 2.1)))
            inclusiones = noise.noise(punto * 88)
            poros = max(0.0, inclusiones - 0.22)
            grano = noise.noise(punto * 145)
            tono = 0.91 + ondulacion * 0.026 + veta * 0.068 - poros * 0.18 + grano * 0.023
            pixeles.extend((*[canal * tono for canal in color], 1.0))
            alturas.append(veta * 0.048 - poros * 0.105 + grano * 0.012)
    imagen.pixels.foreach_set(pixeles)
    imagen.update()
    imagen.pack()
    textura = nodos.new("ShaderNodeTexImage")
    textura.image = imagen
    material.node_tree.links.new(textura.outputs["Color"], piedra.inputs["Base Color"])

    normales = bpy.data.images.new(f"{nombre} relieve", width=dimension, height=dimension, alpha=False)
    normales.colorspace_settings.name = "Non-Color"
    pixeles_normal = []
    for fila in range(dimension):
        for columna in range(dimension):
            izquierda = alturas[fila * dimension + max(0, columna - 1)]
            derecha = alturas[fila * dimension + min(dimension - 1, columna + 1)]
            abajo = alturas[max(0, fila - 1) * dimension + columna]
            arriba = alturas[min(dimension - 1, fila + 1) * dimension + columna]
            x, y = (izquierda - derecha) * 3.0, (abajo - arriba) * 3.0
            longitud = sqrt(x * x + y * y + 1.0)
            pixeles_normal.extend((0.5 + x / longitud * 0.5, 0.5 + y / longitud * 0.5,
                                   0.5 + 0.5 / longitud, 1.0))
    normales.pixels.foreach_set(pixeles_normal)
    normales.update()
    normales.pack()
    textura_normal = nodos.new("ShaderNodeTexImage")
    textura_normal.image = normales
    mapa_normal = nodos.new("ShaderNodeNormalMap")
    material.node_tree.links.new(textura_normal.outputs["Color"], mapa_normal.inputs["Color"])
    material.node_tree.links.new(mapa_normal.outputs["Normal"], piedra.inputs["Normal"])
    return material


def contorno_desgastado(contorno, semilla, desgaste):
    """Recorta las esquinas y añade una muesca tenue a cada canto."""
    aleatorio = Random(semilla)
    puntos = [Vector(punto) for punto in contorno]
    resultado = []
    for i, actual in enumerate(puntos):
        anterior = puntos[i - 1]
        siguiente = puntos[(i + 1) % len(puntos)]
        entrada = actual.lerp(anterior, aleatorio.uniform(0.018, desgaste))
        salida = actual.lerp(siguiente, aleatorio.uniform(0.018, desgaste))
        muesca = actual.lerp(siguiente, aleatorio.uniform(0.28, 0.74))
        muesca *= 1.0 - aleatorio.uniform(0.004, 0.017)
        resultado.extend((tuple(entrada), tuple(salida), tuple(muesca)))
    return resultado


def pieza(nombre, contorno, anillos, materiales):
    lados = len(contorno)
    vertices = [(x * escala, y * escala, altura)
                for altura, escala in anillos for x, y in contorno]
    caras = [tuple(reversed(range(lados)))]
    for nivel in range(len(anillos) - 1):
        inicio = nivel * lados
        for lado in range(lados):
            siguiente = (lado + 1) % lados
            caras.append((inicio + lado, inicio + siguiente,
                          inicio + siguiente + lados, inicio + lado + lados))
    caras.append(tuple(range(len(vertices) - lados, len(vertices))))
    malla = bpy.data.meshes.new(nombre)
    malla.from_pydata(vertices, [], caras)
    malla.update()
    objeto = bpy.data.objects.new(nombre, malla)
    bpy.context.collection.objects.link(objeto)
    for material in materiales:
        malla.materials.append(material)
    uv = malla.uv_layers.new()
    for cara in malla.polygons:
        cara.material_index = int(cara.center.z >= 0.38)
        eje_u = Vector((1, 0, 0))
        eje_v = Vector((0, 1, 0))
        if abs(cara.normal.z) < 0.65:
            eje_u = Vector((-cara.normal.y, cara.normal.x, 0)).normalized()
            eje_v = Vector((0, 0, 1))
        for indice in cara.loop_indices:
            vertice = malla.vertices[malla.loops[indice].vertex_index].co
            uv.data[indice].uv = (0.5 + vertice.dot(eje_u) * 0.5,
                                  0.5 + vertice.dot(eje_v) * 0.5)
    return objeto


bpy.ops.wm.read_factory_settings(use_empty=True)
escena = bpy.context.scene
escena.unit_settings.system = "METRIC"
base = material_piedra("Andesita base", (0.55, 0.48, 0.41))
tapa = material_piedra("Andesita clara", (0.65, 0.57, 0.49))
banca = material_piedra("Piedra de banca", (0.47, 0.48, 0.46))
base_banca = material_piedra("Pedestal oscuro", (0.32, 0.31, 0.29))

hexagono = [(0.94 * cos(pi / 2 + i * pi / 3), 0.94 * sin(pi / 2 + i * pi / 3))
            for i in range(6)]
cuadrado = [(-0.62, -0.62), (0.62, -0.62), (0.62, 0.62), (-0.62, 0.62)]
escala_tapa = 1.16 / 1.24
loseta = pieza("Loseta_Piedra", contorno_desgastado(hexagono, 41, 0.064),
               [(0, 0.92), (0.045, 0.97), (0.34, 0.98), (0.38, 0.97),
                (0.42, 1), (0.54, 1), (0.576, 0.988), (0.60, 0.963)],
               (base, tapa))
plataforma = pieza("Plataforma_Banca", contorno_desgastado(cuadrado, 68, 0.072),
                   [(0, 0.94), (0.045, 0.99), (0.23, 1), (0.33, 0.96), (0.38, 0.87),
                    (0.415, escala_tapa), (0.525, escala_tapa),
                    (0.56, escala_tapa - 0.012), (0.60, escala_tapa - 0.045)],
                   (base_banca, banca))
contorno_adoquin = [(-0.39, -0.5), (0.42, -0.5), (0.5, -0.41), (0.5, 0.41),
                    (0.42, 0.5), (-0.37, 0.5), (-0.5, 0.39), (-0.5, -0.37)]
adoquin = pieza("Adoquin", contorno_adoquin,
                [(0, 0.95), (0.13, 1), (0.78, 1), (0.97, 0.9), (1, 0.82)],
                (base, base))

for objeto in (loseta, plataforma, adoquin):
    bpy.ops.object.select_all(action="DESELECT")
    objeto.select_set(True)
    bpy.context.view_layer.objects.active = objeto
    bpy.ops.export_scene.gltf(
        filepath=str(EXPORTACION / f"{objeto.name.lower()}.glb"),
        export_format="GLB",
        use_selection=True,
    )

plataforma.location.x = 2.4
adoquin.location.x = 4.0
bpy.context.preferences.filepaths.save_version = 0
bpy.ops.wm.save_as_mainfile(filepath=str(RAIZ / "Arte" / "piezas_plaza.blend"))
