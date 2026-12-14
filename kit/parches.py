# parches.py — Kit de parches del hack de Pokémon Ultraluna (generar, aplicar y comprobar).
# parches.py — Patch kit for the Pokémon Ultraluna hack (generate, apply and check).
#
# Qué es: la herramienta con la que se reparte el hack SOLO como parches. Cada jugador pone su
# propio volcado del juego (Ultraluna v1.0) y su propia copia del mod «Pokémon USUM Expansion»;
# el kit no lleva ni la ROM, ni los modelos del mod, ni el code.bin, ni ningún fichero completo
# del juego o del mod: solo diferencias (formato VCDIFF de xdelta3) y un manifiesto con hashes.
# What it is: the tool used to distribute the hack ONLY as patches. Each player supplies their
# own dump of the game (Ultraluna v1.0) and their own copy of the «Pokémon USUM Expansion» mod;
# the kit contains neither the ROM, nor the mod's models, nor code.bin, nor any complete file
# from the game or the mod: only differences (xdelta3 VCDIFF format) and a manifest with hashes.
#
# Órdenes:
#   generar    (lo usa Zero) compara el mod montado con el mod original y con el volcado y crea
#              los parches .xdelta, el manifiesto y el inventario en una carpeta de kit.
#   aplicar    (lo usa el jugador) comprueba los hashes de su volcado y de su mod ANTES de tocar
#              nada, monta el mod del hack en una carpeta de salida nueva y comprueba el resultado.
#              Nunca escribe en los originales del jugador.
#   comprobar  revisa el kit (integridad, que no se cuele nada que no se pueda repartir) y, si se
#              le pasan, las bases del jugador o una carpeta ya montada.
# Commands:
#   generar    (used by Zero) compares the built mod against the original mod and the dump and creates
#              the .xdelta patches, the manifest and the inventory in a kit folder.
#   aplicar    (used by the player) checks the hashes of their dump and their mod BEFORE touching
#              anything, builds the hack's mod in a new output folder and checks the result.
#              It never writes to the player's originals.
#   comprobar  reviews the kit (integrity, that nothing that can't be distributed slips in) and, if
#              they are given, the player's bases or an already built folder.
#
# Recetas (recetas.py, va en el kit): para algunos ficheros, aplicar primero construye en el PC del
# jugador, desde SUS ficheros, datos que no son nuestros (iconos de la Pokédex, recursos de personaje
# de las áreas) y el parche se aplica sobre ese intermedio; así esos datos no viajan en el parche.
# Recipes (recetas.py, included in the kit): for some files, aplicar first builds on the player's
# PC, from THEIR files, data that isn't ours (Pokédex icons, character resources
# for the areas) and the patch is applied on top of that intermediate; this way that data doesn't travel in the patch.
#
# Solo librería estándar de Python (3.8 o más nueva) y xdelta3 3.2.2 (jmacd/xdelta).
# Only the Python standard library (3.8 or newer) and xdelta3 3.2.2 (jmacd/xdelta).
#
# Licencia: GPL-3.0-only. Copyright (C) 2026 ZeroitMods.
# SPDX-License-Identifier: GPL-3.0-only
# Este programa es software libre: puedes repartirlo y modificarlo según los términos de la Licencia Pública General
# de GNU (GPL), versión 3, publicada por la Free Software Foundation. Se reparte con la esperanza de que sea útil, pero
# SIN NINGUNA GARANTÍA, ni siquiera la implícita de COMERCIABILIDAD o de IDONEIDAD PARA UN FIN CONCRETO. Texto completo
# en el fichero LICENSE que va con el kit, o en <https://www.gnu.org/licenses/gpl-3.0.html>.
# El kit va con la GPL-3.0 porque recetas.py adapta código de USUM-Studio (Aqua, https://github.com/Aqua-0/USUM-Studio),
# que tiene esa licencia.
# License: GPL-3.0-only. Copyright (C) 2026 ZeroitMods.
# SPDX-License-Identifier: GPL-3.0-only
# This program is free software: you can redistribute it and modify it under the terms of the GNU General Public License
# (GPL), version 3, published by the Free Software Foundation. It is distributed in the hope that it will be useful, but
# WITHOUT ANY WARRANTY, not even the implied warranty of MERCHANTABILITY or FITNESS FOR A PARTICULAR PURPOSE. Full text
# in the LICENSE file included with the kit, or at <https://www.gnu.org/licenses/gpl-3.0.html>.
# The kit uses the GPL-3.0 because recetas.py adapts code from USUM-Studio (Aqua, https://github.com/Aqua-0/USUM-Studio),
# which has that license.

import argparse
import csv
import datetime
import hashlib
import json
import os
import re
import shutil
import subprocess
import sys
import tempfile

# recetas.py va al lado de este fichero (en el proyecto y en el kit). Se carga sin dejar __pycache__:
# en la carpeta del kit sería un fichero que no debería estar (y «comprobar» lo daría por error).
# recetas.py sits next to this file (in the project and in the kit). It is loaded without leaving __pycache__:
# in the kit folder it would be a file that shouldn't be there (and «comprobar» would flag it as an error).
sys.dont_write_bytecode = True
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
try:
    import recetas  # noqa: E402
except ImportError:
    # Kit descomprimido a medias: mejor un mensaje claro que una traza
    # Kit only partially extracted: better a clear message than a traceback
    print("ERROR: falta recetas.py al lado de parches.py; vuelve a descomprimir el kit entero", file=sys.stderr)
    sys.exit(2)

# =====================================================================================
# Sección: constantes del kit
# Section: kit constants
# =====================================================================================

FORMATO_MANIFIESTO = 2     # 2: entradas con «receta» (11-11-2026)
                           # 2: entries with «receta» (11-11-2026)
TITLE_ID = "00040000001B5100"
VERSION_XDELTA3 = "3.2.2"
NOMBRE_MANIFIESTO = "manifiesto.json"
NOMBRE_INVENTARIO = "inventario.csv"
CARPETA_PARCHES = "parches"
RUTA_MODELOS = "romfs/a/0/9/4"
CARPETA_MOD_ULTRALUNA = "UltraMoon_ExpansionNoModelAndEncounterFile"

# Orígenes posibles de cada fichero del mod montado
# Possible origins of each file in the built mod
ORIGEN_MOD = "mod"                 # igual que el mod Expansion: no se reparte nada
                                   # same as the Expansion mod: nothing is distributed
ORIGEN_PARCHE_MOD = "parche_mod"   # cambiado por nosotros sobre un fichero del mod
                                   # changed by us on top of a mod file
ORIGEN_PARCHE_VOLCADO = "parche_volcado"  # nuevo nuestro sobre un fichero del juego que el mod no trae
                                          # new file of ours on top of a game file that the mod doesn't include
ORIGENES_CON_PARCHE = (ORIGEN_PARCHE_MOD, ORIGEN_PARCHE_VOLCADO)

# Ficheros que la herramienta copia al kit junto a los parches (todo es texto nuestro)
# Files the tool copies into the kit alongside the patches (all of it is our own text)
FICHEROS_HERRAMIENTA = ("parches.py", "recetas.py", "aplicar.bat", "INSTRUCCIONES.md")
# Textos de la release que pueden ir junto al kit (README y licencias, 17-11-2026). Pasan por las
# mismas comprobaciones que el resto (firmas, ficheros del juego o del mod, tamaño)
# Release texts that may go alongside the kit (README and licenses, 17-11-2026). They go through the
# same checks as the rest (signatures, game or mod files, size)
FICHEROS_RELEASE = ("README.md", "LICENSE", "LICENSE-contenido.md")
# Licencia del código del kit (GPL-3.0, 17-11-2026): «generar» la copia al kit desde la carpeta de la herramienta.
# «comprobar» la admite pero no la exige, para no rechazar kits generados antes.
# License of the kit's code (GPL-3.0, 17-11-2026): "generar" copies it into the kit from the tool's folder.
# "comprobar" accepts it but does not require it, so as not to reject kits generated earlier.
FICHERO_LICENCIA = "LICENSE"

# Umbrales de la comprobación de «no se cuela nada»
# Thresholds for the «nothing slips in» check
UMBRAL_LITERALES = 0.5     # más de la mitad del resultado en bytes literales: sospechoso
                           # more than half of the result in literal bytes: suspicious
UMBRAL_TAMANO = 0.5        # parche de más de la mitad del fichero: sospechoso
                           # patch larger than half the file: suspicious

# Extensiones y nombres que nunca pueden ir en un kit
# Extensions and names that can never go into a kit
EXTENSIONES_PROHIBIDAS = (".3ds", ".cci", ".cxi", ".cia", ".app", ".3dsx", ".garc", ".cro", ".bin", ".sav")
TAMANO_MAX_NO_PARCHE = 2 * 1024 * 1024   # nada que no sea un parche pasa de 2 MB (la herramienta mide ~40 KB)
                                         # nothing that isn't a patch exceeds 2 MB (the tool is ~40 KB)
VENTANA_MIN, VENTANA_MAX = 1 << 20, 1 << 31
# Hash del xdelta3.exe oficial 3.2.2 para Windows x86-64, por si va dentro del kit. Es el del .exe
# de dentro del zip de la release (el zip, d48f7651…, es el de la release oficial)
# Hash of the official xdelta3.exe 3.2.2 for Windows x86-64, in case it ships inside the kit. It is the hash of the .exe
# inside the release zip (the zip, d48f7651…, is the official release one)
SHA256_XDELTA3_OFICIAL = "732980d52f9220dc81817ccdd0c295eadce8a0048a24c2a771a73f791ac824e9"
_NOMBRE_PARCHE = re.compile(r"[A-Za-z0-9_.-]+\.xdelta")
TAMANO_MIN_PROPORCION = 4096   # por debajo, la cabecera del parche (~150 B) ya pesa más que el cambio
                               # below that, the patch header (~150 B) already weighs more than the change
_HASH = re.compile(r"^[0-9a-f]{64}$")
# Nombres que Windows reserva (con o sin extensión)
# Names that Windows reserves (with or without extension)
_RESERVADOS = {"CON", "PRN", "AUX", "NUL"} | {f"COM{i}" for i in range(1, 10)} | {f"LPT{i}" for i in range(1, 10)}

# Datos fijos del kit que se publicaría (los repite el manifiesto)
# Fixed data of the kit to be published (repeated by the manifest)
DATOS_KIT = {
    "nombre": "Pokémon Ultraluna: hack de Zero (generaciones 1 a 9 y segunda vuelta)",
    "autor": "Zero",
    "juego": {
        "nombre": "Pokémon Ultraluna",
        "title_id": TITLE_ID,
        "version": "1.0",
    },
    "mod_base": {
        "nombre": "Pokémon USUM Expansion",
        "commit": "596e6b9a09ef74ded99452f1470a92cbc905d362",
        "carpeta": CARPETA_MOD_ULTRALUNA,
        "modelos": "fichero de modelos v1.42 (el «4» que va en romfs/a/0/9/4)",
    },
}


class ErrorKit(Exception):
    """Fallo esperado (datos que no cuadran, rutas no válidas…): se enseña sin traza.

    Expected failure (mismatched data, invalid paths…): shown without a traceback."""


# =====================================================================================
# Sección: utilidades de ficheros, hashes y rutas
# Section: file, hash and path utilities
# =====================================================================================

def sha256_fichero(ruta, avisar=False):
    """SHA-256 de un fichero leído por bloques (vale para los 2,2 GB de los modelos).

    SHA-256 of a file read in blocks (works for the 2.2 GB of the models)."""
    if avisar and os.path.getsize(ruta) > 200 * 1024 * 1024:
        print(f"  (calculando el hash de {os.path.basename(ruta)}, {os.path.getsize(ruta) / 2**30:.1f} GB...)")
    h = hashlib.sha256()
    with open(ruta, "rb") as f:
        for bloque in iter(lambda: f.read(1 << 22), b""):
            h.update(bloque)
    return h.hexdigest()


def _real(ruta):
    """Ruta absoluta real (sigue enlaces) y en minúsculas si el sistema no las distingue.

    Real absolute path (follows links) and lowercase if the system is case-insensitive."""
    return os.path.normcase(os.path.realpath(ruta))


def dentro_de(ruta, carpeta):
    """¿«ruta» es «carpeta» o cuelga de ella?

    Is «ruta» the «carpeta» or does it hang from it?"""
    r, c = _real(ruta), _real(carpeta)
    return r == c or r.startswith(c.rstrip(os.sep) + os.sep)


def ruta_relativa_valida(rel):
    """Una ruta del manifiesto tiene que ser relativa, con «/» y sin «..» (no se sale de la carpeta).
    Tampoco valen tramos que Windows trata raro: nombres reservados (CON, NUL…), caracteres prohibidos
    o de control, y los que acaban en punto o espacio (Windows los recorta y «a.» pisaría a «a»).

    A manifest path must be relative, use «/» and contain no «..» (it must not leave the folder).
    Segments that Windows treats strangely are not allowed either: reserved names (CON, NUL…), forbidden
    or control characters, and those ending in a dot or space (Windows trims them and «a.» would overwrite «a»)."""
    if not isinstance(rel, str) or not rel or rel.startswith("/"):
        return False
    for tramo in rel.split("/"):
        if tramo in ("", ".", "..") or tramo[-1] in (".", " "):
            return False
        if any(c in tramo for c in '\\:<>"|?*') or any(ord(c) < 32 for c in tramo):
            return False
        if tramo.split(".")[0].rstrip().upper() in _RESERVADOS:
            return False
    return True


def es_entero(valor, minimo=0):
    """Entero de verdad (no bool) y no menor que «minimo».

    A real integer (not bool) and not less than «minimo»."""
    return isinstance(valor, int) and not isinstance(valor, bool) and valor >= minimo


def huella_valida(h):
    """Diccionario {sha256, tamano} bien formado.

    Well-formed {sha256, tamano} dictionary."""
    return isinstance(h, dict) and isinstance(h.get("sha256"), str) and bool(_HASH.match(h["sha256"])) \
        and es_entero(h.get("tamano"))


def listar_ficheros(carpeta):
    """Rutas relativas (con «/») de todos los ficheros de una carpeta, ordenadas.

    Relative paths (with «/») of all the files in a folder, sorted."""
    salida = []
    for raiz, _dirs, ficheros in os.walk(carpeta):
        for nombre in ficheros:
            completa = os.path.join(raiz, nombre)
            salida.append(os.path.relpath(completa, carpeta).replace(os.sep, "/"))
    return sorted(salida)


def ventana_origen(tamano_base, tamano_resultado):
    """Ventana de origen de xdelta3 (-B): potencia de dos que abarca la base entera (mínimo 1 MiB).
    Si la ventana es menor que la base, xdelta3 no ve las coincidencias lejanas y el parche crece.

    xdelta3 source window (-B): a power of two that covers the whole base (minimum 1 MiB).
    If the window is smaller than the base, xdelta3 cannot see distant matches and the patch grows."""
    necesario = max(tamano_base, tamano_resultado, 1 << 20)
    ventana = 1 << 20
    while ventana < necesario:
        ventana <<= 1
    return ventana


def nombre_parche_valido(nombre):
    """Nombre de parche aceptable: solo letras, cifras, «_.-», acaba en .xdelta y no es reservado de Windows.

    Acceptable patch name: only letters, digits, «_.-», ends in .xdelta and is not a Windows reserved name."""
    return isinstance(nombre, str) and _NOMBRE_PARCHE.fullmatch(nombre) is not None \
        and nombre.split(".")[0].upper() not in _RESERVADOS


def nombre_parche(rel):
    """Nombre del fichero de parche de una ruta: «romfs/a/0/8/3» -> «romfs_a_0_8_3.xdelta».

    Patch file name for a path: «romfs/a/0/8/3» -> «romfs_a_0_8_3.xdelta»."""
    return rel.replace("/", "_") + ".xdelta"


def leer_manifiesto(kit):
    """Lee y valida el manifiesto de un kit.

    Reads and validates a kit's manifest."""
    ruta = os.path.join(kit, NOMBRE_MANIFIESTO)
    if not os.path.isfile(ruta):
        raise ErrorKit(f"no está {NOMBRE_MANIFIESTO} en la carpeta del kit: {kit}")
    with open(ruta, encoding="utf-8") as f:
        man = json.load(f)
    if not isinstance(man, dict) or man.get("formato") != FORMATO_MANIFIESTO:
        raise ErrorKit(f"formato de manifiesto desconocido: {man.get('formato') if isinstance(man, dict) else man!r}")
    if not isinstance(man.get("ficheros"), list) or not isinstance(man.get("excepciones_literales", {}), dict):
        raise ErrorKit("el manifiesto no tiene una lista de ficheros válida")
    rutas = [e.get("ruta", "").lower() for e in man["ficheros"] if isinstance(e, dict) and isinstance(e.get("ruta"), str)]
    todas = set(rutas)
    for r in rutas:
        partes = r.split("/")
        for i in range(1, len(partes)):
            if "/".join(partes[:i]) in todas:
                raise ErrorKit(f"una ruta del manifiesto es carpeta de otra: {'/'.join(partes[:i])}")
    rutas_vistas, parches_vistos = set(), set()
    for e in man["ficheros"]:
        if not isinstance(e, dict) or not ruta_relativa_valida(e.get("ruta")):
            raise ErrorKit(f"ruta no válida en el manifiesto: {e.get('ruta') if isinstance(e, dict) else e!r}")
        # Dos rutas que en Windows son la misma (mayúsculas) harían que una pisara a la otra
        # Two paths that are the same on Windows (case-insensitive) would make one overwrite the other
        clave = e["ruta"].lower()
        if clave in rutas_vistas:
            raise ErrorKit(f"ruta repetida en el manifiesto: {e['ruta']}")
        rutas_vistas.add(clave)
        if e.get("origen") not in (ORIGEN_MOD,) + ORIGENES_CON_PARCHE:
            raise ErrorKit(f"origen desconocido en el manifiesto: {e.get('origen')!r}")
        if not huella_valida(e.get("base")) or not huella_valida(e.get("resultado")):
            raise ErrorKit(f"hashes no válidos en el manifiesto: {e['ruta']}")
        if e["origen"] == ORIGEN_MOD:
            # Un fichero igual al mod no lleva parche: si lo lleva, ese parche no lo revisaría nadie
            # A file identical to the mod gets no patch: if it had one, nobody would review that patch
            if "parche" in e or "receta" in e:
                raise ErrorKit(f"{e['ruta']} es igual al mod y no puede llevar parche ni receta")
            continue
        if "receta" in e:
            validar_receta(e)
            # Si la receta ya da el resultado entero, no hace falta parche
            # If the recipe already yields the whole result, no patch is needed
            if "parche" not in e and e["receta"]["intermedio"] == e["resultado"]:
                continue
        p = e.get("parche")
        if not isinstance(p, dict):
            raise ErrorKit(f"falta el parche de {e['ruta']} en el manifiesto")
        nombre = p.get("fichero")
        if not nombre_parche_valido(nombre) or nombre.lower() in parches_vistos:
            raise ErrorKit(f"nombre de parche no válido o repetido en el manifiesto: {nombre!r}")
        parches_vistos.add(nombre.lower())
        ventana = p.get("ventana")
        if not es_entero(ventana, VENTANA_MIN) or ventana > VENTANA_MAX or ventana & (ventana - 1):
            raise ErrorKit(f"ventana no válida para {e['ruta']}: {ventana!r}")
        if not isinstance(p.get("sha256"), str) or not _HASH.match(p["sha256"]):
            raise ErrorKit(f"hash del parche no válido para {e['ruta']}")
    return man


def validar_receta(e):
    """La receta de una entrada del manifiesto: tipo conocido, parámetros con la forma esperada, las entradas
    que pide ese tipo (de dónde salen, su ruta y su hash) y el hash del intermedio.

    The recipe of a manifest entry: known type, parameters with the expected shape, the inputs
    that type requires (where they come from, their path and hash) and the hash of the intermediate."""
    r = e["receta"]
    if not isinstance(r, dict) or set(r) != {"tipo", "parametros", "entradas", "intermedio"}:
        raise ErrorKit(f"receta mal formada en {e['ruta']}")
    if r["tipo"] not in recetas.TIPOS:
        raise ErrorKit(f"receta desconocida en {e['ruta']}: {r['tipo']!r}")
    if not recetas.parametros_validos(r["tipo"], r["parametros"]):
        raise ErrorKit(f"parámetros no válidos en la receta de {e['ruta']}")
    if not huella_valida(r["intermedio"]):
        raise ErrorKit(f"hash del intermedio no válido en la receta de {e['ruta']}")
    esperadas = recetas.ENTRADAS[r["tipo"]]
    if not isinstance(r["entradas"], dict) or set(r["entradas"]) != set(esperadas):
        raise ErrorKit(f"entradas no válidas en la receta de {e['ruta']}")
    for nombre, (de, rel) in esperadas.items():
        x = r["entradas"][nombre]
        if not huella_valida(x) or x.get("de") != de or x.get("ruta") != rel:
            raise ErrorKit(f"la entrada {nombre} de la receta de {e['ruta']} no es la esperada")


def tiene_parche(e):
    """¿La entrada lleva fichero de parche? (las del mod no; las de una receta que ya da el resultado, tampoco)

    Does the entry have a patch file? (mod entries don't; neither do those of a recipe that already gives the result)"""
    return e["origen"] in ORIGENES_CON_PARCHE and "parche" in e


def ruta_parche(kit, entrada):
    """Ruta del fichero de parche de una entrada; nunca fuera de la carpeta parches\\ del kit.

    Path of an entry's patch file; never outside the kit's patches\\ folder."""
    carpeta = os.path.join(kit, CARPETA_PARCHES)
    ruta = os.path.join(carpeta, entrada["parche"]["fichero"])
    if not dentro_de(ruta, carpeta):
        raise ErrorKit(f"el parche de {entrada['ruta']} se sale del kit")
    return ruta


# =====================================================================================
# Sección: dónde está cada base (volcado y mod del jugador)
# Section: where each base is (the player's dump and mod)
# =====================================================================================

def resolver_mod(carpeta):
    """Carpeta del mod Expansion para Ultraluna. Acepta la propia carpeta (con exefs\\ y romfs\\),
    la que la contiene (lo que sale al descomprimir el zip) o la de un nivel más.

    Expansion mod folder for Ultra Moon. Accepts the folder itself (with exefs\\ and romfs\\),
    the one containing it (what comes out when unzipping the zip) or the one one level further."""
    if carpeta is None:
        return None
    candidatas = [carpeta, os.path.join(carpeta, CARPETA_MOD_ULTRALUNA)]
    if os.path.isdir(carpeta):
        for sub in sorted(os.listdir(carpeta)):
            candidatas.append(os.path.join(carpeta, sub, CARPETA_MOD_ULTRALUNA))
    for c in candidatas:
        if os.path.isfile(os.path.join(c, "exefs", "code.bin")) and os.path.isdir(os.path.join(c, "romfs")):
            return c
    raise ErrorKit(f"no encuentro el mod Expansion de Ultraluna (con exefs\\code.bin y romfs\\) en: {carpeta}")


def ruta_en_volcado(volcado, rel):
    """Ruta de un fichero del juego original. «volcado» puede ser la carpeta romfs\\ extraída
    (la que tiene a\\ y los .cro) o la que contiene romfs\\ y exefs\\.

    Path of a file from the original game. «volcado» can be the extracted romfs\\ folder
    (the one with a\\ and the .cro files) or the one containing romfs\\ and exefs\\."""
    if os.path.isdir(os.path.join(volcado, "romfs")):
        return os.path.join(volcado, *rel.split("/"))
    if rel.startswith("romfs/"):
        return os.path.join(volcado, *rel[len("romfs/"):].split("/"))
    raise ErrorKit(f"{rel} está fuera del romfs y la carpeta del volcado solo es el romfs: {volcado}")


def ruta_en_mod(mod, modelos, rel):
    """Ruta de un fichero del mod Expansion; el de modelos puede venir aparte (--modelos).

    Path of an Expansion mod file; the models one may come separately (--modelos)."""
    if rel == RUTA_MODELOS and modelos:
        return modelos
    return os.path.join(mod, *rel.split("/"))


def ruta_base(entrada, volcado, mod, modelos):
    """Fichero del jugador del que parte una entrada del manifiesto.

    Player's file from which a manifest entry starts."""
    if entrada["origen"] == ORIGEN_PARCHE_VOLCADO:
        return ruta_en_volcado(volcado, entrada["ruta"])
    return ruta_en_mod(mod, modelos, entrada["ruta"])


def ruta_entrada_receta(x, volcado, mod, modelos):
    """Fichero del jugador que usa una receta: de su volcado o de su mod.

    Player's file used by a recipe: from their dump or their mod."""
    if x["de"] == "volcado":
        return ruta_en_volcado(volcado, x["ruta"])
    return ruta_en_mod(mod, modelos, x["ruta"])


def construir_intermedio(e, base, destino, volcado, mod, modelos):
    """Construye en «destino» el intermedio de la receta de una entrada con los ficheros del jugador.

    Builds in «destino» the intermediate of an entry's recipe using the player's files."""
    r = e["receta"]
    entradas = {n: ruta_entrada_receta(x, volcado, mod, modelos) for n, x in r["entradas"].items()}
    try:
        recetas.construir(r["tipo"], base, destino, r["parametros"], entradas)
    except recetas.FormatoMalo as ex:
        raise ErrorKit(f"{e['ruta']}: la receta {r['tipo']} no se puede hacer: {ex}") from None


# =====================================================================================
# Sección: xdelta3
# Section: xdelta3
# =====================================================================================

def buscar_xdelta3(indicado=None, kit=None):
    """xdelta3.exe: el indicado, el que esté al lado del kit o el del PATH, en ese orden.

    xdelta3.exe: the specified one, the one next to the kit or the one on the PATH, in that order."""
    candidatos = []
    if indicado:
        candidatos.append(indicado)
    if kit:
        candidatos += [os.path.join(kit, "xdelta3.exe"), os.path.join(kit, "xdelta3")]
    for nombre in ("xdelta3", "xdelta3.exe"):
        encontrado = shutil.which(nombre)
        if encontrado:
            candidatos.append(encontrado)
    for c in candidatos:
        if os.path.isfile(c):
            # Ruta absoluta: Windows no lanza bien un programa con ruta relativa y barras «/»
            # Absolute path: Windows doesn't launch a program properly with a relative path and «/» slashes
            return os.path.abspath(c)
    raise ErrorKit("no encuentro xdelta3: ponlo al lado del kit (xdelta3.exe) o pásalo con --xdelta3")


def version_xdelta3(xdelta3):
    """Versión que dice «xdelta3 -V» (p. ej. «3.2.2»).

    Version reported by «xdelta3 -V» (e.g. «3.2.2»)."""
    proc = subprocess.run([xdelta3, "-V"], capture_output=True, text=True, errors="replace")
    m = re.search(r"Xdelta version (\S+),", proc.stdout + proc.stderr)
    return m.group(1) if m else "desconocida"


def exigir_version(xdelta3):
    """Los parches usan la compresión y la verificación de la 3.2.2: con otra versión, mejor no seguir.

    The patches use the compression and verification of 3.2.2: with another version, better not to continue."""
    version = version_xdelta3(xdelta3)
    if version != VERSION_XDELTA3:
        raise ErrorKit(f"hace falta xdelta3 {VERSION_XDELTA3} y este es {version}: {xdelta3}")
    return version


def ejecutar(orden):
    """Lanza un programa (sin shell) y para con su mensaje si falla.

    Launches a program (without a shell) and stops with its message if it fails."""
    proc = subprocess.run(orden, capture_output=True, text=True, errors="replace")
    if proc.returncode != 0:
        raise ErrorKit(f"falló {os.path.basename(orden[0])}: {(proc.stderr or proc.stdout).strip()[:500]}")
    return proc


def _abs(*rutas):
    """Rutas absolutas para xdelta3: una relativa que empezara por «-» se leería como opción.

    Absolute paths for xdelta3: a relative one starting with «-» would be read as an option."""
    return [os.path.abspath(r) for r in rutas]


def codificar(xdelta3, base, resultado, parche, ventana):
    """Crea el parche (VCDIFF, compresión -9, ventana de origen que abarca la base).

    Creates the patch (VCDIFF, -9 compression, source window covering the base)."""
    base, resultado, parche = _abs(base, resultado, parche)
    ejecutar([xdelta3, "-e", "-9", "-f", "-B", str(ventana), "-s", base, resultado, parche])


def decodificar(xdelta3, base, parche, salida, ventana):
    """Aplica un parche sobre su base y deja el resultado en «salida».

    Applies a patch onto its base and leaves the result in «salida»."""
    base, parche, salida = _abs(base, parche, salida)
    ejecutar([xdelta3, "-d", "-f", "-B", str(ventana), "-s", base, parche, salida])


def cabecera_aplicacion(xdelta3, parche):
    """Cabecera de aplicación del parche según «xdelta3 printhdr» ("" si no tiene).
    En la 3.2.2 lleva el nombre corto (sin carpetas) y la huella del resultado y de la base:
    «<nombre>#<hash>//<nombre>#<hash>/». Para el kit, «3#…//3#…/» o «code.bin#…//code.bin#…/».

    Patch application header according to «xdelta3 printhdr» ("" if it has none).
    In 3.2.2 it contains the short name (no folders) and the fingerprint of the result and of the base:
    «<nombre>#<hash>//<nombre>#<hash>/». For the kit, «3#…//3#…/» or «code.bin#…//code.bin#…/»."""
    proc = ejecutar([xdelta3, "printhdr"] + _abs(parche))
    for linea in proc.stdout.splitlines():
        if linea.startswith("VCDIFF application header:"):
            return linea.split(":", 1)[1].strip()
    return ""


def cabecera_limpia(cabecera):
    """La cabecera solo puede ser vacía o «nombre#huella//nombre#huella/», con nombres cortos
    (sin «/», «\\» ni «:»): así no lleva rutas de la máquina donde se generó.

    The header can only be empty or «nombre#huella//nombre#huella/», with short names
    (without «/», «\\» or «:»): this way it carries no paths from the machine where it was generated."""
    nombre = r"[A-Za-z0-9_.\-]{0,64}"
    return cabecera == "" or re.fullmatch(rf"{nombre}#[0-9a-f]{{64}}//{nombre}#[0-9a-f]{{64}}/", cabecera) is not None


# Instrucciones de «printdelta»: ADD y RUN son bytes literales; CPY_n copia de la base (S@) o
# de lo ya escrito del resultado (T@).
# «printdelta» instructions: ADD and RUN are literal bytes; CPY_n copies from the base (S@) or
# from what has already been written of the result (T@).
_INSTRUCCION = re.compile(r"\b(ADD|RUN|CPY_\d+)\s+(\d+)(?:\s+([ST])@\d+)?")


def contar_instrucciones(lineas):
    """Suma los bytes de cada tipo de instrucción de la salida de «xdelta3 printdelta».

    Sums the bytes of each instruction type from the output of «xdelta3 printdelta»."""
    cuenta = {"literales": 0, "copia_base": 0, "copia_resultado": 0}
    for linea in lineas:
        partes = linea.split()
        # Solo las filas de instrucciones: «desplazamiento código tipo tamaño ...»
        # Only the instruction rows: «offset code type size ...»
        if len(partes) < 4 or not partes[0].isdigit() or not partes[1].isdigit():
            continue
        for tipo, tamano, donde in _INSTRUCCION.findall(linea):
            n = int(tamano)
            if tipo in ("ADD", "RUN"):
                cuenta["literales"] += n
            elif donde == "S":
                cuenta["copia_base"] += n
            else:
                cuenta["copia_resultado"] += n
    return cuenta


def medir_parche(xdelta3, parche, tamano_resultado=None):
    """Cuenta cuántos bytes del resultado salen literales del parche y cuántos se copian de la base.
    Si se da el tamaño del resultado, las tres cuentas tienen que sumarlo: si no, alguna fila de
    «printdelta» no se ha entendido y la medida no vale.

    Counts how many bytes of the result come as literals from the patch and how many are copied from the base.
    If the result size is given, the three counts must add up to it: otherwise some row of
    «printdelta» was not understood and the measurement is not valid."""
    with tempfile.TemporaryFile() as errores:
        # stderr a un fichero: si fuera a una tubería sin leer, xdelta3 podría quedarse bloqueado
        # stderr to a file: if it went to an unread pipe, xdelta3 could block
        with subprocess.Popen([xdelta3, "printdelta"] + _abs(parche), stdout=subprocess.PIPE,
                              stderr=errores, text=True, errors="replace") as proc:
            cuenta = contar_instrucciones(proc.stdout)
        errores.seek(0)
        err = errores.read().decode("utf-8", "replace")
    if proc.returncode != 0:
        raise ErrorKit(f"xdelta3 printdelta falló con {os.path.basename(parche)}: {err.strip()[:300]}")
    if tamano_resultado is not None and sum(cuenta.values()) != tamano_resultado:
        raise ErrorKit(f"la medida de {os.path.basename(parche)} no cuadra: {sum(cuenta.values())} "
                       f"bytes contados y el resultado mide {tamano_resultado}")
    return cuenta


def falla_sin_base(xdelta3, parche):
    """True si el parche NO se puede aplicar sin su base (lo normal: depende del fichero del jugador).
    Se lanza en una carpeta temporal vacía para que xdelta3 no encuentre nada por su nombre.

    True if the patch can NOT be applied without its base (the normal case: it depends on the player's file).
    It runs in an empty temporary folder so that xdelta3 finds nothing by its name."""
    parche = os.path.abspath(parche)
    with tempfile.TemporaryDirectory() as tmp:
        proc = subprocess.run([xdelta3, "-d", "-f", parche, os.path.join(tmp, "x")], cwd=tmp,
                              capture_output=True, text=True, errors="replace")
    return proc.returncode != 0


# =====================================================================================
# Sección: generar (crea el kit a partir del mod montado)
# Section: generar (creates the kit from the built mod)
# =====================================================================================

def leer_lista_hashes(ruta):
    """Lista de hashes del estilo «sha256 *ruta».

    List of hashes in the style «sha256 *ruta»."""
    lista = {}
    with open(ruta, encoding="utf-8") as f:
        for linea in f:
            linea = linea.strip()
            if not linea:
                continue
            h, rel = linea.split(None, 1)
            lista[rel.lstrip("*")] = h.lower()
    return lista


def clasificar(montado, volcado, mod, modelos):
    """Origen de cada fichero del mod montado y su base. Devuelve una lista de diccionarios.
    - igual que el mod                        -> ORIGEN_MOD
    - el mod lo trae pero es distinto         -> ORIGEN_PARCHE_MOD (parche contra el del mod)
    - el mod no lo trae y el juego sí         -> ORIGEN_PARCHE_VOLCADO (parche contra el del juego)
    - ni el mod ni el juego lo traen          -> error: no hay de dónde partir

    Origin of each file of the assembled mod and its base. Returns a list of dictionaries.
    - same as the mod                        -> ORIGEN_MOD
    - the mod has it but it differs          -> ORIGEN_PARCHE_MOD (patch against the mod's)
    - the mod lacks it and the game has it   -> ORIGEN_PARCHE_VOLCADO (patch against the game's)
    - neither the mod nor the game has it    -> error: nothing to start from"""
    entradas = []
    for rel in listar_ficheros(montado):
        destino = os.path.join(montado, *rel.split("/"))
        resultado = {"sha256": sha256_fichero(destino, avisar=True), "tamano": os.path.getsize(destino)}
        base_mod = ruta_en_mod(mod, modelos, rel)
        if os.path.isfile(base_mod):
            base = {"sha256": sha256_fichero(base_mod, avisar=True), "tamano": os.path.getsize(base_mod)}
            origen = ORIGEN_MOD if base["sha256"] == resultado["sha256"] else ORIGEN_PARCHE_MOD
            ruta_b = base_mod
        else:
            try:
                base_vol = ruta_en_volcado(volcado, rel)
            except ErrorKit:
                base_vol = None
            if not base_vol or not os.path.isfile(base_vol):
                raise ErrorKit(f"{rel} no está ni en el mod ni en el juego: no se puede dar como parche")
            base = {"sha256": sha256_fichero(base_vol), "tamano": os.path.getsize(base_vol)}
            origen = ORIGEN_PARCHE_VOLCADO
            ruta_b = base_vol
            if base["tamano"] == 0:
                raise ErrorKit(f"{rel}: la base del juego está vacía; el parche llevaría el fichero entero")
        entradas.append({"ruta": rel, "origen": origen, "base": base, "resultado": resultado,
                         "_ruta_base": ruta_b, "_ruta_resultado": destino})
    return entradas


def comprobar_salida_libre(carpeta, prohibidas):
    """La carpeta de salida no puede estar dentro de una entrada ni contenerla, ni tener nada dentro.

    The output folder cannot be inside an entry or contain one, nor have anything inside."""
    for p in prohibidas:
        if p and (dentro_de(carpeta, p) or dentro_de(p, carpeta)):
            raise ErrorKit(f"la carpeta de salida no puede estar dentro de una entrada ni contenerla: {carpeta} / {p}")
    if os.path.exists(carpeta) and (not os.path.isdir(carpeta) or os.listdir(carpeta)):
        raise ErrorKit(f"la carpeta de salida ya existe y no está vacía: {carpeta}")


def leer_excepciones(valores):
    """«--permitir-literales RUTA=motivo»: ficheros cuyo parche puede llevar más de la mitad literal,
    con el porqué. Se guardan en el manifiesto y «comprobar» los da por buenos solo a ellos.

    «--permitir-literales RUTA=motivo»: files whose patch may be more than half literal,
    with the reason. They are saved in the manifest and «comprobar» accepts only those."""
    excepciones = {}
    for v in valores or []:
        ruta, sep, motivo = v.partition("=")
        if not sep or not ruta_relativa_valida(ruta) or not motivo.strip():
            raise ErrorKit(f"--permitir-literales necesita «ruta=motivo»: {v!r}")
        excepciones[ruta] = motivo.strip()
    return excepciones


def leer_recetas(valores):
    """«--receta RUTA=TIPO»: ficheros cuyo parche se hace sobre el intermedio de una receta (recetas.py).

    «--receta RUTA=TIPO»: files whose patch is made against the intermediate of a recipe (recetas.py)."""
    pedidas = {}
    for v in valores or []:
        ruta, sep, tipo = v.partition("=")
        if not sep or not ruta_relativa_valida(ruta) or tipo not in recetas.TIPOS:
            raise ErrorKit(f"--receta necesita «ruta=tipo» con tipo {' o '.join(recetas.TIPOS)}: {v!r}")
        pedidas[ruta] = tipo
    return pedidas


def preparar_receta(tipo, e, montado, volcado, mod, modelos, carpeta):
    """Saca los parámetros de la receta comparando la base con el resultado, construye el intermedio en «carpeta»
    con el mismo código que usará aplicar y devuelve (receta para el manifiesto, ruta del intermedio).

    Derives the recipe parameters by comparing the base with the result, builds the intermediate in «carpeta»
    with the same code that apply will use and returns (recipe for the manifest, intermediate path)."""
    entradas = {}
    for nombre, (de, rel) in recetas.ENTRADAS[tipo].items():
        ruta = ruta_en_volcado(volcado, rel) if de == "volcado" else ruta_en_mod(mod, modelos, rel)
        if not os.path.isfile(ruta):
            raise ErrorKit(f"la receta {tipo} de {e['ruta']} necesita {rel} {'del juego' if de == 'volcado' else 'del mod'}")
        entradas[nombre] = (ruta, {"de": de, "ruta": rel, "sha256": sha256_fichero(ruta), "tamano": os.path.getsize(ruta)})
    destino = os.path.join(carpeta, nombre_parche(e["ruta"]) + ".intermedio")
    try:
        if tipo == recetas.RECETA_ICONOS:
            # Las especies de las imágenes nuevas salen de a/1/2/4 del mod montado (parte 12)
            # The species of the new images come from a/1/2/4 of the built mod (part 12)
            a124 = os.path.join(montado, "romfs", "a", "1", "2", "4")
            parametros = {"especies": recetas.deducir_iconos(e["_ruta_base"], e["_ruta_resultado"], a124)}
        else:
            parametros = {"miembros": recetas.deducir_personajes(e["_ruta_base"], e["_ruta_resultado"],
                                                                 entradas["a200"][0])}
            if not parametros["miembros"]:
                raise ErrorKit(f"{e['ruta']}: no hay ningún área que la receta {tipo} pueda rehacer")
        recetas.construir(tipo, e["_ruta_base"], destino, parametros, {n: v[0] for n, v in entradas.items()})
    except recetas.FormatoMalo as ex:
        raise ErrorKit(f"{e['ruta']}: la receta {tipo} no vale: {ex}") from None
    # Las entradas y la base pudieron cambiar mientras tanto (otro proceso): el manifiesto llevaría otro hash
    # The entries and the base may have changed in the meantime (another process): the manifest would carry a different hash
    for nombre, (ruta, h) in entradas.items():
        if sha256_fichero(ruta) != h["sha256"]:
            raise ErrorKit(f"{h['ruta']} ha cambiado mientras se generaba la receta de {e['ruta']}")
    if sha256_fichero(e["_ruta_base"]) != e["base"]["sha256"]:
        raise ErrorKit(f"la base de {e['ruta']} ha cambiado mientras se generaba su receta")
    receta = {"tipo": tipo, "parametros": parametros, "entradas": {n: v[1] for n, v in entradas.items()},
              "intermedio": {"sha256": sha256_fichero(destino), "tamano": os.path.getsize(destino)}}
    return receta, destino


def texto_de_kit(valor, por_defecto, opcion):
    """Nombre o autor del kit: el de la opción (sin espacios en los extremos) o el de serie si no se da.
    Se niega si queda vacío o lleva saltos de línea u otros caracteres de control, que romperían
    el inventario y lo que enseña el manifiesto.

    Kit name or author: the one from the option (without surrounding spaces) or the default if none is given.
    It is rejected if empty or if it contains line breaks or other control characters, which would break
    the inventory and what the manifest shows."""
    if valor is None:
        return por_defecto
    texto = valor.strip()
    # Los controles se miran en el valor entero (también en los extremos) e incluyen los C1 (U+0080-U+009F)
    # Control characters are checked on the whole value (also at the ends) and include the C1 range (U+0080-U+009F)
    if not texto or any(ord(c) < 32 or 127 <= ord(c) <= 159 for c in valor):
        raise ErrorKit(f"{opcion} no puede ir vacío ni llevar caracteres de control: {valor!r}")
    return texto


def orden_generar(args):
    """Crea el kit: parches, manifiesto, inventario y copia de la herramienta.
    Se monta en una carpeta hermana «<kit>.a-medias», se pasa la comprobación entera y solo
    entonces se le pone el nombre del kit; si algo falla, se quita lo creado.

    Creates the kit: patches, manifest, inventory and a copy of the tool.
    It is assembled in a sibling folder «<kit>.a-medias», the full check is run and only
    then is it given the kit's name; if anything fails, what was created is removed."""
    # Nombre y autor del kit: se validan antes de hacer nada, para no generar un kit sin nombre o sin autor
    # Kit name and author: validated before doing anything, to avoid generating a kit with no name or no author
    nombre_kit = texto_de_kit(args.nombre, DATOS_KIT["nombre"], "--nombre")
    autor_kit = texto_de_kit(args.autor, DATOS_KIT["autor"], "--autor")
    xdelta3 = buscar_xdelta3(args.xdelta3)
    version = exigir_version(xdelta3)
    mod = resolver_mod(args.mod)
    montado, volcado, kit = args.montado, args.volcado, os.path.abspath(args.kit)
    trabajo = kit.rstrip("\\/") + ".a-medias"
    entradas_generar = [montado, volcado, args.mod, mod, args.modelos, args.lista_hashes]
    comprobar_salida_libre(kit, entradas_generar)
    comprobar_salida_libre(trabajo, entradas_generar)
    excepciones = leer_excepciones(args.permitir_literales)
    pedidas = leer_recetas(args.receta)
    aqui = os.path.dirname(os.path.abspath(__file__))
    # La herramienta y su licencia tienen que estar al lado de este fichero: sin LICENSE no se genera el kit
    # The tool and its license must be next to this file: without LICENSE the kit is not generated
    faltan = [n for n in (*FICHEROS_HERRAMIENTA, FICHERO_LICENCIA) if not os.path.isfile(os.path.join(aqui, n))]
    if faltan:
        raise ErrorKit(f"faltan ficheros de la herramienta para el kit: {', '.join(faltan)}")

    # 1. Clasificar; si hay lista de hashes, el mod montado tiene que cuadrar con ella
    #    (otro proceso puede estar cambiándolo)
    # 1. Classify; if there is a hash list, the built mod must match it
    #    (another process may be changing it)
    print("Leyendo el mod montado y clasificando cada fichero...")
    entradas = clasificar(montado, volcado, mod, args.modelos)
    if args.lista_hashes:
        lista = leer_lista_hashes(args.lista_hashes)
        actual = {e["ruta"]: e["resultado"]["sha256"] for e in entradas}
        if lista != actual:
            distintos = sorted(set(lista.items()) ^ set(actual.items()))
            raise ErrorKit(f"el mod montado no cuadra con la lista de hashes ({len(distintos)} diferencias, p. ej. {distintos[:3]})")
    rutas = {e["ruta"] for e in entradas}
    nombres = [nombre_parche(e["ruta"]) for e in entradas if e["origen"] in ORIGENES_CON_PARCHE]
    malos = [n for n in nombres if not nombre_parche_valido(n)]
    repetidos = sorted({n for n in nombres if [x.lower() for x in nombres].count(n.lower()) > 1})
    if malos or repetidos:
        raise ErrorKit(f"nombres de parche no válidos o repetidos: {malos + repetidos}")
    for ruta in excepciones:
        if ruta not in rutas:
            raise ErrorKit(f"--permitir-literales nombra un fichero que no está en el mod: {ruta}")
    con_base = {e["ruta"] for e in entradas if e["origen"] in ORIGENES_CON_PARCHE}
    for ruta in pedidas:
        if ruta not in con_base:
            raise ErrorKit(f"--receta nombra un fichero que no va como parche: {ruta}")

    os.makedirs(trabajo, exist_ok=True)
    try:
        # 2. Parches y comprobación de cada uno (se aplica sobre la base y tiene que salir igual). Con receta,
        #    el parche va sobre el intermedio, que se construye en una carpeta que se quita antes de comprobar
        # 2. Patches and checking each one (applied on the base, it must come out identical). With a recipe,
        #    the patch goes on the intermediate, which is built in a folder that is removed before checking
        os.makedirs(os.path.join(trabajo, CARPETA_PARCHES))
        intermedios = os.path.join(trabajo, ".intermedios")
        for e in entradas:
            if e["origen"] not in ORIGENES_CON_PARCHE:
                continue
            base_parche = e["_ruta_base"]
            if e["ruta"] in pedidas:
                print(f"  receta {pedidas[e['ruta']]} para {e['ruta']}")
                os.makedirs(intermedios, exist_ok=True)
                e["receta"], base_parche = preparar_receta(pedidas[e["ruta"]], e, montado, volcado, mod,
                                                           args.modelos, intermedios)
                if e["receta"]["intermedio"] == e["resultado"]:
                    print("    la receta da el fichero entero: no lleva parche")
                    continue
            ventana = ventana_origen(os.path.getsize(base_parche), e["resultado"]["tamano"])
            nombre = nombre_parche(e["ruta"])
            ruta_p = os.path.join(trabajo, CARPETA_PARCHES, nombre)
            print(f"  parche de {e['ruta']} ({e['origen']}{', sobre la receta' if 'receta' in e else ''})")
            codificar(xdelta3, base_parche, e["_ruta_resultado"], ruta_p, ventana)
            with tempfile.TemporaryDirectory(dir=trabajo) as tmp:
                prueba = os.path.join(tmp, "prueba")
                decodificar(xdelta3, base_parche, ruta_p, prueba, ventana)
                if sha256_fichero(prueba) != e["resultado"]["sha256"]:
                    raise ErrorKit(f"el parche de {e['ruta']} no reproduce el fichero")
            # La base pudo cambiar desde que se clasificó (otro proceso): el manifiesto llevaría otro hash
            # The base may have changed since it was classified (another process): the manifest would carry a different hash
            if sha256_fichero(e["_ruta_base"]) != e["base"]["sha256"]:
                raise ErrorKit(f"la base de {e['ruta']} ha cambiado mientras se generaba el kit")
            cabecera = cabecera_aplicacion(xdelta3, ruta_p)
            if not cabecera or not cabecera_limpia(cabecera):
                raise ErrorKit(f"cabecera inesperada en el parche de {e['ruta']}: {cabecera!r}")
            e["parche"] = {"fichero": nombre, "sha256": sha256_fichero(ruta_p),
                           "tamano": os.path.getsize(ruta_p), "ventana": ventana}
            e["medida"] = medir_parche(xdelta3, ruta_p, e["resultado"]["tamano"])
        shutil.rmtree(intermedios, ignore_errors=True)
        if os.path.exists(intermedios):
            raise ErrorKit(f"no se ha podido quitar la carpeta de intermedios: {intermedios}")

        # 3. Manifiesto (sin rutas locales: solo rutas relativas y hashes)
        # 3. Manifest (no local paths: only relative paths and hashes)
        man = dict(DATOS_KIT)
        # Nombre del hack y autor que verá el jugador: los de «--nombre» y «--autor», o los de DATOS_KIT
        # Hack name and author that the player will see: those from «--nombre» and «--autor», or from DATOS_KIT
        man.update({"nombre": nombre_kit, "autor": autor_kit})
        man.update({
            "formato": FORMATO_MANIFIESTO,
            "version": args.version,
            "fecha": datetime.date.today().isoformat(),
            "xdelta3": {"version": version, "codificar": "-e -9 -B <ventana> -s <base o intermedio de la receta>"},
            "excepciones_literales": excepciones,
            "ficheros": [{k: v for k, v in e.items() if not k.startswith("_")} for e in entradas],
        })
        with open(os.path.join(trabajo, NOMBRE_MANIFIESTO), "w", encoding="utf-8", newline="\n") as f:
            json.dump(man, f, ensure_ascii=False, indent=1)
            f.write("\n")
        escribir_inventario(os.path.join(trabajo, NOMBRE_INVENTARIO), man)

        # 4. Copia de la herramienta para el jugador (parches.py, recetas.py, aplicar.bat, INSTRUCCIONES.md) y de
        #    la licencia de su código (LICENSE, GPL-3.0)
        # 4. Copy of the tool for the player (parches.py, recetas.py, aplicar.bat, INSTRUCCIONES.md) and of
        #    the license for its code (LICENSE, GPL-3.0)
        for nombre in (*FICHEROS_HERRAMIENTA, FICHERO_LICENCIA):
            shutil.copyfile(os.path.join(aqui, nombre), os.path.join(trabajo, nombre))

        # 5. La misma comprobación que «comprobar»: si algo no se puede repartir, no hay kit
        # 5. The same check as «comprobar»: if anything can't be distributed, there is no kit
        errores, avisos, _filas = revisar_contenido_kit(trabajo, leer_manifiesto(trabajo), xdelta3, volcado)
        for a in avisos:
            print(f"AVISO: {a}")
        if errores:
            raise ErrorKit("el kit no pasa la comprobación:\n  - " + "\n  - ".join(errores))

        # 6. Nombre final (la carpeta del kit, si existía, estaba vacía)
        # 6. Final name (the kit folder, if it existed, was empty)
        if os.path.isdir(kit):
            os.rmdir(kit)
        os.rename(trabajo, kit)
    except BaseException:
        # «<kit>.a-medias» lo ha creado esta orden: se quita para no dejar un kit a medias
        # «<kit>.a-medias» was created by this command: it is removed so as not to leave a half-built kit
        shutil.rmtree(trabajo, ignore_errors=True)
        raise

    resumen_kit(kit, man)
    return 0


def escribir_inventario(ruta, man):
    """Inventario en CSV: cada fichero con su origen, la base esperada, el resultado y el parche.

    CSV inventory: each file with its origin, the expected base, the result and the patch."""
    with open(ruta, "w", encoding="utf-8", newline="") as f:
        w = csv.writer(f)
        w.writerow(["ruta", "origen", "base_sha256", "base_tamano", "resultado_sha256", "resultado_tamano",
                    "receta", "parche", "parche_tamano", "literales", "copia_base"])
        for e in man["ficheros"]:
            p = e.get("parche", {})
            m = e.get("medida", {})
            w.writerow([e["ruta"], e["origen"], e["base"]["sha256"], e["base"]["tamano"],
                        e["resultado"]["sha256"], e["resultado"]["tamano"], e.get("receta", {}).get("tipo", ""),
                        p.get("fichero", ""), p.get("tamano", ""), m.get("literales", ""), m.get("copia_base", "")])


def resumen_kit(kit, man):
    """Recuento por origen y tamaño total del kit.

    Count by origin and total size of the kit."""
    cuenta = {}
    for e in man["ficheros"]:
        cuenta[e["origen"]] = cuenta.get(e["origen"], 0) + 1
    total = sum(os.path.getsize(os.path.join(kit, r)) for r in listar_ficheros(kit))
    print(f"Kit: {len(man['ficheros'])} ficheros en el mod; " + ", ".join(f"{k} {v}" for k, v in sorted(cuenta.items())))
    print(f"Tamaño total del kit: {total:,} bytes")


# =====================================================================================
# Sección: comprobar bases (lo comparten aplicar y comprobar)
# Section: check bases (shared by aplicar and comprobar)
# =====================================================================================

def comprobar_bases(man, volcado, mod, modelos):
    """Mira que cada fichero del que parte el kit exista y tenga el hash esperado.
    Devuelve la lista de problemas (vacía si todo cuadra). No escribe nada.

    Checks that each file the kit starts from exists and has the expected hash.
    Returns the list of problems (empty if everything matches). Writes nothing."""
    problemas = []
    for e in man["ficheros"]:
        try:
            ruta = ruta_base(e, volcado, mod, modelos)
        except ErrorKit as ex:
            problemas.append(f"{e['ruta']}: {ex}")
            continue
        quien = "del juego" if e["origen"] == ORIGEN_PARCHE_VOLCADO else "del mod"
        if not os.path.isfile(ruta):
            problemas.append(f"falta {e['ruta']} {quien} ({ruta})")
            continue
        if os.path.getsize(ruta) != e["base"]["tamano"]:
            problemas.append(f"{e['ruta']} {quien}: mide {os.path.getsize(ruta)} y debería medir {e['base']['tamano']}")
            continue
        if sha256_fichero(ruta, avisar=True) != e["base"]["sha256"]:
            problemas.append(f"{e['ruta']} {quien}: el contenido no es el esperado (otra versión o modificado)")
    # Ficheros del jugador que usan las recetas (p. ej. a/2/0/0 del juego, que no está en el mod)
    # Player files used by the recipes (e.g. a/2/0/0 of the game, which isn't in the mod)
    vistos = set()
    for e in man["ficheros"]:
        for x in e.get("receta", {}).get("entradas", {}).values():
            if (x["de"], x["ruta"]) in vistos:
                continue
            vistos.add((x["de"], x["ruta"]))
            quien = "del juego" if x["de"] == "volcado" else "del mod"
            try:
                ruta = ruta_entrada_receta(x, volcado, mod, modelos)
            except ErrorKit as ex:
                problemas.append(f"{x['ruta']}: {ex}")
                continue
            if not os.path.isfile(ruta):
                problemas.append(f"falta {x['ruta']} {quien} ({ruta})")
            elif os.path.getsize(ruta) != x["tamano"] or sha256_fichero(ruta, avisar=True) != x["sha256"]:
                problemas.append(f"{x['ruta']} {quien}: el contenido no es el esperado (otra versión o modificado)")
    return problemas


def comprobar_parches_kit(kit, man):
    """Cada parche del manifiesto existe en el kit y tiene su hash. Devuelve los problemas.

    Each patch in the manifest exists in the kit and has its hash. Returns the problems."""
    problemas = []
    for e in man["ficheros"]:
        if not tiene_parche(e):
            continue
        ruta = ruta_parche(kit, e)
        if not os.path.isfile(ruta):
            problemas.append(f"falta el parche {e['parche']['fichero']}")
        elif sha256_fichero(ruta) != e["parche"]["sha256"]:
            problemas.append(f"el parche {e['parche']['fichero']} está dañado (hash distinto)")
    return problemas


# =====================================================================================
# Sección: aplicar (lo usa el jugador)
# Section: aplicar (used by the player)
# =====================================================================================

def pedir_si_falta(valor, pregunta):
    """En la ventana del .bat, pide por teclado las rutas que no se han pasado (hasta que se escriba algo).

    In the .bat window, asks via keyboard for the paths that were not passed (until something is typed)."""
    if valor:
        return valor
    if not sys.stdin or not sys.stdin.isatty():
        raise ErrorKit(f"falta un dato: {pregunta}")
    while True:
        try:
            respuesta = input(pregunta + "\n> ").strip().strip('"')
        except EOFError:
            raise ErrorKit(f"falta un dato: {pregunta}") from None
        if respuesta:
            return respuesta
        print("  (no has escrito nada; prueba otra vez)")


def orden_aplicar(args):
    """Monta el mod del hack en una carpeta nueva a partir del volcado y del mod del jugador.

    Assembles the hack's mod in a new folder from the dump and the player's mod."""
    kit = args.kit
    man = leer_manifiesto(kit)
    volcado = pedir_si_falta(args.volcado, "Carpeta romfs extraída de TU volcado de Ultraluna v1.0:")
    mod_indicado = pedir_si_falta(args.mod, "Carpeta del mod Expansion (la del zip descomprimido):")
    mod = resolver_mod(mod_indicado)
    modelos = args.modelos
    if not modelos and not os.path.isfile(os.path.join(mod, *RUTA_MODELOS.split("/"))):
        modelos = pedir_si_falta(None, "Fichero de modelos v1.42 del mod (el que se llama «4»):")
    salida = os.path.abspath(pedir_si_falta(args.salida, "Carpeta NUEVA donde dejar el resultado:"))

    # 1. Antes de escribir nada: xdelta3, carpeta de salida, parches y bases del jugador.
    #    Se mira la carpeta del mod tal como la ha dado el jugador y la que se ha encontrado dentro.
    # 1. Before writing anything: xdelta3, output folder, patches and the player's bases.
    #    Check the mod folder as the player gave it and the one found inside it.
    xdelta3 = buscar_xdelta3(args.xdelta3, kit)
    exigir_version(xdelta3)
    comprobar_salida_libre(salida, [kit, volcado, mod_indicado, mod, modelos])
    print("Comprobando el kit...")
    problemas = comprobar_parches_kit(kit, man)
    print("Comprobando tu volcado y tu mod (puede tardar un minuto por los modelos)...")
    problemas += comprobar_bases(man, volcado, mod, modelos)
    if problemas:
        raise ErrorKit("no se ha tocado nada. Problemas:\n  - " + "\n  - ".join(problemas))

    # 2. Montaje en una carpeta temporal dentro de la salida; solo al final se le pone su nombre
    # Primera carpeta de la cadena que no existe: si algo falla, se quita desde ahí
    # 2. Build in a temporary folder inside the output; only at the end is it given its final name
    # First folder in the chain that doesn't exist: if anything fails, it is removed from there
    primera_nueva = None
    c = salida
    while not os.path.exists(c):
        primera_nueva = c
        padre = os.path.dirname(c)
        if padre == c:
            break
        c = padre
    os.makedirs(salida, exist_ok=True)
    trabajo = os.path.join(salida, ".a-medias")
    final = os.path.join(salida, TITLE_ID)
    os.makedirs(trabajo)
    try:
        for e in man["ficheros"]:
            destino = os.path.join(trabajo, *e["ruta"].split("/"))
            if not dentro_de(destino, trabajo):
                raise ErrorKit(f"{e['ruta']} se sale de la carpeta de salida")
            os.makedirs(os.path.dirname(destino), exist_ok=True)
            base = ruta_base(e, volcado, mod, modelos)
            if e["origen"] == ORIGEN_MOD:
                print(f"  copia   {e['ruta']}")
                shutil.copyfile(base, destino)
            else:
                origen_parche = base
                if "receta" in e:
                    # La receta rehace con tus ficheros lo que no es nuestro; el parche va sobre lo que sale
                    # The recipe rebuilds with your files what isn't ours; the patch goes on top of the result
                    print(f"  receta  {e['ruta']} ({e['receta']['tipo']}; puede tardar un minuto)")
                    origen_parche = destino + ".intermedio"
                    construir_intermedio(e, base, origen_parche, volcado, mod, modelos)
                    h = e["receta"]["intermedio"]
                    if os.path.getsize(origen_parche) != h["tamano"] or sha256_fichero(origen_parche) != h["sha256"]:
                        raise ErrorKit(f"{e['ruta']}: la receta no ha dado lo esperado; el resultado no vale")
                if "parche" in e:
                    print(f"  parche  {e['ruta']}")
                    decodificar(xdelta3, origen_parche, ruta_parche(kit, e), destino, e["parche"]["ventana"])
                    if origen_parche != base:
                        os.remove(origen_parche)
                else:
                    os.replace(origen_parche, destino)
            if os.path.getsize(destino) != e["resultado"]["tamano"] or sha256_fichero(destino) != e["resultado"]["sha256"]:
                raise ErrorKit(f"{e['ruta']} no ha salido como debe; el resultado no vale")
        os.rename(trabajo, final)
    except BaseException:
        # «.a-medias» (y la carpeta de salida, si no existía) los ha creado esta orden: se quitan
        # para no dejar un mod a medias
        # «.a-medias» (and the output folder, if it didn't exist) were created by this command: they are removed
        # so as not to leave a half-built mod
        shutil.rmtree(trabajo, ignore_errors=True)
        if primera_nueva:
            # Solo carpetas vacías: rmdir no borra nada que tenga contenido
            # Empty folders only: rmdir doesn't delete anything that has content
            c = salida
            while True:
                try:
                    os.rmdir(c)
                except OSError:
                    break
                if _real(c) == _real(primera_nueva):
                    break
                c = os.path.dirname(c)
        raise

    print(f"\nListo: {len(man['ficheros'])} ficheros comprobados en\n  {final}")
    # Todo lo de dentro: el resultado lleva exefs, romfs, SpritesCredits (créditos de los sprites) y README.txt
    # Everything inside: the output contains exefs, romfs, SpritesCredits (sprite credits) and README.txt
    print(f"Copia TODO lo que hay DENTRO de esa carpeta {TITLE_ID} (las carpetas exefs, romfs y SpritesCredits y README.txt)")
    print(f"en la carpeta de mods de Azahar, ...\\load\\mods\\{TITLE_ID}\\ (ver INSTRUCCIONES.md).")
    return 0


# =====================================================================================
# Sección: comprobar
# Section: check
# =====================================================================================

_RUTA_LOCAL = re.compile(r"[A-Za-z]:[\\/]|^\\\\|[\\/](Users|home)[\\/]", re.IGNORECASE)


def textos_de(valor):
    """Todas las cadenas (claves y valores) de un dato leído de JSON.

    All the strings (keys and values) of data read from JSON."""
    if isinstance(valor, str):
        yield valor
    elif isinstance(valor, dict):
        for k, v in valor.items():
            yield k
            yield from textos_de(v)
    elif isinstance(valor, list):
        for v in valor:
            yield from textos_de(v)
_FIRMAS_INICIO = (b"CRAG", b"NCSD", b"NCCH", b"IVFC", b"SARC", b"BCLM")


def firma_del_juego(cabeza):
    """¿Los primeros bytes son de un fichero del juego? GARC (CRAG), CRO (CRO0 en 0x80),
    romfs (IVFC) y NCSD/NCCH (.3ds/.cci/.cxi/.app), que llevan la firma en 0x100, tras la RSA.

    Are the first bytes from a game file? GARC (CRAG), CRO (CRO0 at 0x80),
    romfs (IVFC) and NCSD/NCCH (.3ds/.cci/.cxi/.app), which carry the signature at 0x100, after the RSA."""
    return cabeza[:4] in _FIRMAS_INICIO or cabeza[0x80:0x84] == b"CRO0" or cabeza[0x100:0x104] in (b"NCSD", b"NCCH")


def revisar_contenido_kit(kit, man, xdelta3, volcado=None):
    """Que no se cuele nada que no se pueda repartir. Devuelve (errores, avisos, filas de la tabla).
    Con «volcado», también compara cada fichero del kit con todos los del juego del mismo tamaño.

    Make sure nothing slips through that cannot be distributed. Returns (errors, warnings, table rows).
    With «volcado», it also compares each file in the kit against all game files of the same size."""
    errores, avisos, filas = [], [], []
    hashes_juego = set()
    for e in man["ficheros"]:
        hashes_juego.add(e["resultado"]["sha256"])
        hashes_juego.add(e["base"]["sha256"])
        # Lo que construye una receta y los ficheros del jugador que usa tampoco pueden ir en el kit
        # What a recipe builds and the player's files it uses must not go in the kit either
        receta = e.get("receta", {})
        if receta:
            hashes_juego.add(receta["intermedio"]["sha256"])
            hashes_juego.update(x["sha256"] for x in receta["entradas"].values())
    excepciones = man.get("excepciones_literales", {})

    # Tamaños del volcado, para no hashear 3,5 GB: solo se comparan los de tamaño igual
    # Dump sizes, to avoid hashing 3.5 GB: only files of equal size are compared
    tamanos_volcado = {}
    if volcado:
        for rel in listar_ficheros(volcado):
            ruta = os.path.join(volcado, *rel.split("/"))
            tamanos_volcado.setdefault(os.path.getsize(ruta), []).append(ruta)

    # 1. Ficheros del kit: solo los esperados, ni extensiones ni firmas del juego, ni copias de un
    #    fichero del juego o del mod, y nada grande que no sea un parche
    # 1. Kit files: only the expected ones, no game extensions or signatures, no copies of a
    #    game or mod file, and nothing large that is not a patch
    parches = {f"{CARPETA_PARCHES}/{e['parche']['fichero']}" for e in man["ficheros"] if tiene_parche(e)}
    esperados = {NOMBRE_MANIFIESTO, NOMBRE_INVENTARIO, "xdelta3.exe", *FICHEROS_RELEASE, *FICHEROS_HERRAMIENTA} | parches
    # La herramienta entera tiene que ir en el kit (sin recetas.py, aplicar no arranca)
    # The whole tool must be in the kit (without recetas.py, aplicar does not start)
    for nombre in FICHEROS_HERRAMIENTA:
        if not os.path.isfile(os.path.join(kit, nombre)):
            errores.append(f"falta {nombre} en el kit")
    for rel in listar_ficheros(kit):
        ruta = os.path.join(kit, *rel.split("/"))
        nombre = os.path.basename(rel).lower()
        tam = os.path.getsize(ruta)
        if rel not in esperados:
            errores.append(f"fichero que no debería estar en el kit: {rel}")
        if nombre.endswith(EXTENSIONES_PROHIBIDAS) or nombre in ("code.bin", "exheader.bin", "romfs.bin"):
            errores.append(f"tipo de fichero prohibido en el kit: {rel}")
        h = sha256_fichero(ruta)
        if h in hashes_juego:
            errores.append(f"{rel} es un fichero del juego o del mod completo")
        for otro in tamanos_volcado.get(tam, []):
            if sha256_fichero(otro) == h:
                errores.append(f"{rel} es un fichero del juego completo")
        with open(ruta, "rb") as f:
            cabeza = f.read(0x104)
        if firma_del_juego(cabeza):
            errores.append(f"{rel} tiene la firma de un fichero del juego")
        if rel not in parches and tam > TAMANO_MAX_NO_PARCHE:
            errores.append(f"{rel} mide {tam:,} bytes: demasiado para no ser un parche")
        if rel == "xdelta3.exe" and h != SHA256_XDELTA3_OFICIAL:
            errores.append("xdelta3.exe no es el oficial de la 3.2.2")
        if rel.endswith((".md", ".json", ".csv", ".py", ".bat")):
            try:
                with open(ruta, encoding="utf-8") as f:
                    f.read()
            except UnicodeDecodeError:
                errores.append(f"{rel} no es texto")

    # 2. Rutas locales en los textos del kit (el manifiesto y el inventario no deben llevar ninguna)
    # 2. Local paths in the kit's texts (the manifest and the inventory must not contain any)
    for nombre in (NOMBRE_MANIFIESTO, NOMBRE_INVENTARIO):
        ruta = os.path.join(kit, nombre)
        if os.path.isfile(ruta):
            with open(ruta, encoding="utf-8") as f:
                texto = f.read()
            cadenas = list(textos_de(json.loads(texto))) if nombre == NOMBRE_MANIFIESTO else texto.split(",")
            if any(_RUTA_LOCAL.search(c) for c in cadenas):
                errores.append(f"{nombre} lleva una ruta local")

    # 3. Cada parche: base no vacía, no se aplica sin base, cabecera sin nombres, copia de su base
    #    y bytes literales. Más de la mitad literal es un error salvo excepción escrita en el manifiesto.
    # 3. Each patch: non-empty base, not applied without a base, header without names, copy of its base
    #    and literal bytes. More than half literal is an error unless there is an exception written in the manifest.
    for e in man["ficheros"]:
        if not tiene_parche(e):
            if "receta" in e:
                # La receta da el fichero entero con los ficheros del jugador: no viaja nada en el kit
                # The recipe produces the whole file from the player's files: nothing travels in the kit
                filas.append((e["ruta"], e["origen"], e["resultado"]["tamano"], 0, 0, e["resultado"]["tamano"], 0.0))
            continue
        ruta = ruta_parche(kit, e)
        if not os.path.isfile(ruta):
            continue  # ya lo cuenta comprobar_parches_kit
                      # comprobar_parches_kit already reports it
        tam_res = e["resultado"]["tamano"]
        tam_p = os.path.getsize(ruta)
        if e["base"]["tamano"] == 0:
            errores.append(f"{e['ruta']}: parche contra un fichero vacío (sería el fichero entero)")
        if not cabecera_limpia(cabecera_aplicacion(xdelta3, ruta)):
            errores.append(f"{e['ruta']}: la cabecera del parche lleva nombres o rutas")
        if not falla_sin_base(xdelta3, ruta):
            errores.append(f"{e['ruta']}: el parche se aplica sin base (lleva el fichero entero)")
        try:
            medida = medir_parche(xdelta3, ruta, tam_res)
        except ErrorKit as ex:
            errores.append(str(ex))
            continue
        # Lo que viaja en el parche: los literales y lo que se copia de lo ya escrito (T@); solo
        # lo copiado de la base (S@) sale del fichero del jugador
        # What travels in the patch: the literals and what is copied from what was already written (T@); only
        # what is copied from the base (S@) comes from the player's file
        propio = medida["literales"] + medida["copia_resultado"]
        fr_lit = propio / tam_res if tam_res else 1.0
        fr_tam = tam_p / tam_res if tam_res >= TAMANO_MIN_PROPORCION else 0.0
        if medida["copia_base"] == 0:
            errores.append(f"{e['ruta']}: el parche no copia nada de su base (no se puede dar como parche, ni con excepción)")
        if fr_lit > UMBRAL_LITERALES or fr_tam > UMBRAL_TAMANO:
            texto = f"{e['ruta']}: {fr_lit:.0%} del resultado sale literal del parche y el parche mide el {fr_tam:.0%} del fichero"
            if e["ruta"] in excepciones:
                avisos.append(f"{texto} (excepción: {excepciones[e['ruta']]})")
            else:
                errores.append(f"{texto}; si es contenido propio, hay que decirlo con --permitir-literales")
        filas.append((e["ruta"], e["origen"], tam_res, tam_p, propio, medida["copia_base"], fr_lit))
    for ruta in excepciones:
        avisos.append(f"excepción de literales escrita en el manifiesto: {ruta}")
    return errores, avisos, filas


def orden_comprobar(args):
    """Comprueba el kit y, si se pasan, las bases del jugador o una carpeta ya montada.

    Checks the kit and, if provided, the player's bases or an already assembled folder."""
    kit = args.kit
    man = leer_manifiesto(kit)
    xdelta3 = buscar_xdelta3(args.xdelta3, kit)
    exigir_version(xdelta3)
    errores = comprobar_parches_kit(kit, man)

    # Contenido del kit (lo que se repartiría)
    # Kit contents (what would be distributed)
    errores_c, avisos, filas = revisar_contenido_kit(kit, man, xdelta3, args.volcado)
    errores += errores_c
    # «del parche»: bytes que viajan en el parche (literales y copias de lo ya escrito); «de la base»: del jugador
    # "from the patch": bytes that travel in the patch (literals and copies of what was already written); "from the base": from the player
    print(f"{'fichero':24} {'origen':15} {'fichero B':>11} {'parche B':>10} {'del parche':>10} {'de la base':>11} {'%':>5}")
    for ruta, origen, tam_res, tam_p, lit, cb, fr in filas:
        print(f"{ruta:24} {origen:15} {tam_res:>11,} {tam_p:>10,} {lit:>10,} {cb:>11,} {fr:>5.1%}")
    total = sum(os.path.getsize(os.path.join(kit, r)) for r in listar_ficheros(kit))
    print(f"Tamaño total del kit: {total:,} bytes")

    # Bases del jugador (opcional)
    # Player bases (optional)
    if args.volcado or args.mod:
        if not (args.volcado and args.mod):
            raise ErrorKit("para comprobar las bases hacen falta --volcado y --mod")
        errores += comprobar_bases(man, args.volcado, resolver_mod(args.mod), args.modelos)

    # Carpeta ya montada (opcional): los mismos ficheros y los mismos hashes que el manifiesto
    # Folder already assembled (optional): the same files and the same hashes as the manifest
    if args.carpeta:
        esperado = {e["ruta"]: e["resultado"] for e in man["ficheros"]}
        hay = listar_ficheros(args.carpeta)
        for rel in sorted(set(hay) - set(esperado)):
            errores.append(f"la carpeta tiene un fichero que el kit no da: {rel}")
        iguales = 0
        for rel, res in sorted(esperado.items()):
            ruta = os.path.join(args.carpeta, *rel.split("/"))
            if not os.path.isfile(ruta):
                errores.append(f"a la carpeta le falta {rel}")
            elif os.path.getsize(ruta) != res["tamano"] or sha256_fichero(ruta, avisar=True) != res["sha256"]:
                errores.append(f"{rel} de la carpeta no es igual al resultado del kit")
            else:
                iguales += 1
        print(f"Carpeta: {iguales} de {len(esperado)} ficheros iguales byte a byte al resultado del kit")

    for a in avisos:
        print(f"AVISO: {a}")
    if errores:
        print("PROBLEMAS:\n  - " + "\n  - ".join(errores))
        return 1
    print("Comprobación correcta.")
    return 0


# =====================================================================================
# Sección: línea de órdenes
# Section: command line
# =====================================================================================

def crear_parser():
    """Argumentos de las tres órdenes.

    Arguments for the three commands."""
    p = argparse.ArgumentParser(description="Kit de parches del hack de Pokémon Ultraluna.")
    sub = p.add_subparsers(dest="orden", required=True)

    g = sub.add_parser("generar", help="crea el kit (parches y manifiesto) desde el mod montado")
    g.add_argument("--montado", required=True, help="carpeta del mod montado (la de 00040000001B5100)")
    g.add_argument("--volcado", required=True, help="romfs extraído del juego original")
    g.add_argument("--mod", required=True, help="mod Expansion original (carpeta de Ultraluna del zip)")
    g.add_argument("--modelos", help="fichero de modelos v1.42 si no está en el mod (romfs/a/0/9/4)")
    g.add_argument("--kit", required=True, help="carpeta nueva y vacía para el kit")
    g.add_argument("--version", required=True, help="versión del kit")
    # Nombre del hack y autor que se apuntan en el manifiesto; sin ellos, los de DATOS_KIT
    # Hack name and author written into the manifest; without them, those from DATOS_KIT are used
    g.add_argument("--nombre", help=f"nombre del hack en el manifiesto (de serie, «{DATOS_KIT['nombre']}»)")
    g.add_argument("--autor", help=f"autor del kit en el manifiesto (de serie, «{DATOS_KIT['autor']}»)")
    g.add_argument("--lista-hashes", help="lista «sha256 *ruta» con la que tiene que cuadrar el mod montado")
    g.add_argument("--xdelta3", help="ruta de xdelta3.exe")
    g.add_argument("--permitir-literales", action="append", metavar="RUTA=MOTIVO",
                   help="fichero cuyo parche puede ir más de la mitad literal, con el porqué (se apunta en el manifiesto)")
    g.add_argument("--receta", action="append", metavar="RUTA=TIPO",
                   help="fichero cuyo parche va sobre lo que construye una receta con los ficheros del jugador "
                        f"({', '.join(recetas.TIPOS)}; ver recetas.py)")

    a = sub.add_parser("aplicar", help="monta el hack en una carpeta nueva con tu volcado y tu mod")
    a.add_argument("--kit", default=os.path.dirname(os.path.abspath(__file__)), help="carpeta del kit (por defecto, la de este script)")
    a.add_argument("--volcado", help="romfs extraído de tu volcado de Ultraluna v1.0")
    a.add_argument("--mod", help="carpeta del mod Expansion descomprimido")
    a.add_argument("--modelos", help="fichero de modelos v1.42 (si no lo has puesto ya en romfs/a/0/9/4 del mod)")
    a.add_argument("--salida", help="carpeta nueva para el resultado")
    a.add_argument("--xdelta3", help="ruta de xdelta3.exe")

    c = sub.add_parser("comprobar", help="revisa el kit y, si se pasan, tus bases o una carpeta montada")
    c.add_argument("--kit", default=os.path.dirname(os.path.abspath(__file__)), help="carpeta del kit")
    c.add_argument("--volcado", help="romfs de tu volcado (para comprobar las bases)")
    c.add_argument("--mod", help="mod Expansion (para comprobar las bases)")
    c.add_argument("--modelos", help="fichero de modelos v1.42")
    c.add_argument("--carpeta", help="carpeta ya montada para comparar con el resultado del kit")
    c.add_argument("--xdelta3", help="ruta de xdelta3.exe")
    return p


def main(argv=None):
    """Punto de entrada: lanza la orden y enseña los fallos esperados sin traza.

    Entry point: runs the command and shows expected failures without a traceback."""
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(errors="replace")
    args = crear_parser().parse_args(argv)
    ordenes = {"generar": orden_generar, "aplicar": orden_aplicar, "comprobar": orden_comprobar}
    try:
        return ordenes[args.orden](args)
    except ErrorKit as ex:
        print(f"ERROR: {ex}", file=sys.stderr)
        return 2
    except (OSError, ValueError) as ex:
        # Disco lleno, permisos, manifiesto o lista de hashes mal escritos…
        # Disk full, permissions, manifest or hash list badly written…
        print(f"ERROR: {type(ex).__name__}: {ex}", file=sys.stderr)
        return 2


if __name__ == "__main__":
    sys.exit(main())
