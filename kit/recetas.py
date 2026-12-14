# recetas.py — Recetas del kit de parches: rehacen en el PC del jugador, a partir de SUS ficheros (su volcado y su
# mod), datos que no son nuestros y que, si no, irían dentro de los parches como bytes literales.
# recetas.py — Patch kit recipes: they rebuild on the player's PC, from THEIR files (their dump and their
# mod), data that is not ours and that would otherwise go inside the patches as literal bytes.
#
# Qué es: un módulo sin dependencias del proyecto (solo librería estándar, Python 3.8 o más nuevo) que viaja dentro del
# kit junto a parches.py. Una receta toma la base del jugador (un fichero de su volcado o de su mod) y otros ficheros
# suyos («entradas»), y construye un fichero intermedio. Si el intermedio ya es el resultado, no hace falta parche; si
# no, el parche xdelta3 se hace contra el intermedio, no contra la base. Las recetas son deterministas: mismo código y
# mismas entradas dan los mismos bytes, y el manifiesto lleva el SHA-256 de cada entrada y del intermedio.
# What it is: a module with no project dependencies (standard library only, Python 3.8 or newer) that travels inside the
# kit alongside parches.py. A recipe takes the player's base (a file from their dump or their mod) and other files
# of theirs ("inputs"), and builds an intermediate file. If the intermediate is already the result, no patch is needed; if
# not, the xdelta3 patch is made against the intermediate, not against the base. Recipes are deterministic: same code and
# same inputs give the same bytes, and the manifest holds the SHA-256 of each input and of the intermediate.
#
# Recetas:
#   iconos-pokedex     a/2/7/3: imágenes de la página de arriba de la lista de la Pokédex. Se sacan de los retratos de
#                      a/2/4/4 del mod (tabla a/2/7/7) y se añaden al final del a/2/7/3 del juego. Es el mismo código que
#                      usa la herramienta interna de la lista de la Pokédex (no publicada), que importa este módulo.
#   personajes-areas   a/0/8/3: recurso de un modelo de personaje (CM de a/2/0/0 del juego) añadido a la lista de
#                      personajes (contenedor AC, ranura 3) de un área, comprimido con LZ11 como USUM-Studio. Copia de lo
#                      que hace la herramienta interna de eventos (no publicada); unas pruebas
#                      internas comprueban que las dos dan los mismos bytes.
# Recipes:
#   iconos-pokedex     a/2/7/3: images for the top page of the Pokédex list. They are taken from the portraits in
#                      a/2/4/4 of the mod (table a/2/7/7) and appended to the end of the game's a/2/7/3. It is the same code that
#                      the internal Pokédex list tool (unpublished) uses, which imports this module.
#   personajes-areas   a/0/8/3: resource of a character model (CM from the game's a/2/0/0) added to the character list
#                      (AC container, slot 3) of an area, compressed with LZ11 like USUM-Studio. A copy of
#                      what the internal events tool (unpublished) does; some internal tests
#                      check that both produce the same bytes.
#
# Formatos (mismas referencias que el código original): GARC v6 (USUM-Studio formats/archive.cpp), LZ11
# (formats/compression.cpp), contenedores de Game Freak (formats/container.cpp) y BFLIM ETC1A4.
# Formats (same references as the original code): GARC v6 (USUM-Studio formats/archive.cpp), LZ11
# (formats/compression.cpp), Game Freak containers (formats/container.cpp) and BFLIM ETC1A4.
#
# Licencia: GPL-3.0-only. Copyright (C) 2026 ZeroitMods.
# Partes adaptadas de USUM-Studio: Copyright (C) Aqua (Aqua-0).
# SPDX-License-Identifier: GPL-3.0-only
# Este fichero adapta código de USUM-Studio build 6 (Aqua, https://github.com/Aqua-0/USUM-Studio, commit dbe3451,
# licencia GPL-3.0): la compresión LZ11 (formats/compression.cpp), la escritura de GARC (formats/archive.cpp) y los
# contenedores de Game Freak (formats/container.cpp). Cambios de ZeroitMods (11-11-2026): pasado de C++ a Python, solo
# con lo que necesitan las recetas. Por eso el código del kit (parches.py, recetas.py y aplicar.bat) va con la
# GPL-3.0. Es software libre: puedes repartirlo y modificarlo según esa licencia. Se reparte SIN NINGUNA GARANTÍA, ni
# siquiera la implícita de COMERCIABILIDAD o de IDONEIDAD PARA UN FIN CONCRETO. Texto completo en el fichero LICENSE
# que va con el kit, o en <https://www.gnu.org/licenses/gpl-3.0.html>.
# License: GPL-3.0-only. Copyright (C) 2026 ZeroitMods.
# Parts adapted from USUM-Studio: Copyright (C) Aqua (Aqua-0).
# SPDX-License-Identifier: GPL-3.0-only
# This file adapts code from USUM-Studio build 6 (Aqua, https://github.com/Aqua-0/USUM-Studio, commit dbe3451,
# GPL-3.0 license): the LZ11 compression (formats/compression.cpp), the GARC writing (formats/archive.cpp) and the
# Game Freak containers (formats/container.cpp). ZeroitMods changes (11-11-2026): ported from C++ to Python, only
# with what the recipes need. That is why the kit's code (parches.py, recetas.py and aplicar.bat) is released under the
# GPL-3.0. It is free software: you can redistribute and modify it under that license. It is distributed WITHOUT ANY WARRANTY, not
# even the implied warranty of MERCHANTABILITY or FITNESS FOR A PARTICULAR PURPOSE. Full text in the LICENSE file
# that ships with the kit, or at <https://www.gnu.org/licenses/gpl-3.0.html>.

import struct

# =====================================================================================
# Sección: constantes
# Section: constants
# =====================================================================================

RECETA_ICONOS = "iconos-pokedex"
RECETA_PERSONAJES = "personajes-areas"
TIPOS = (RECETA_ICONOS, RECETA_PERSONAJES)

TAM_RETRATO = 0x80 + 128 * 128      # retrato de a/2/4/4: cabecera de 0x80 B y 128×128 en ETC1A4
                                    # a/2/4/4 portrait: 0x80 B header and 128×128 in ETC1A4
PARTE_IMAGENES_A124 = 12            # a/1/2/4, parte 12: por especie, (u16 imágenes, u16 primera imagen en a/2/7/3)
                                    # a/1/2/4, part 12: per species, (u16 images, u16 first image in a/2/7/3)
ALINEACION_PERSONAJES = 128         # overworld_document.cpp:647-649 (cp/ac.write(128))


class FormatoMalo(ValueError):
    """Un fichero no tiene el formato que la receta espera.

    A file does not have the format the recipe expects."""


# =====================================================================================
# Sección: LZ11 (igual que la herramienta interna de eventos, no publicada)
# Section: LZ11 (same as the internal events tool, unpublished)
# =====================================================================================

def descomprimir_lz11(b):
    """Descomprime un bloque LZ11 (primer byte 0x11). Si no empieza por 0x11, lo devuelve tal cual.

    Decompresses an LZ11 block (first byte 0x11). If it does not start with 0x11, returns it as is."""
    if not b or b[0] != 0x11:
        return bytes(b)
    tam = struct.unpack_from("<I", b, 0)[0] >> 8
    pos = 4
    if tam == 0:
        tam = struct.unpack_from("<I", b, 4)[0]
        pos = 8
    salida = bytearray()
    try:
        while len(salida) < tam:
            banderas = b[pos]
            pos += 1
            for bit in range(7, -1, -1):
                if len(salida) >= tam:
                    break
                if not banderas & (1 << bit):
                    salida.append(b[pos])
                    pos += 1
                    continue
                a = b[pos]
                if a >> 4 == 0:
                    c, d = b[pos + 1], b[pos + 2]
                    pos += 3
                    largo = ((a & 15) << 4) + (c >> 4) + 17
                    distancia = ((c & 15) << 8) + d + 1
                elif a >> 4 == 1:
                    c, d, e = b[pos + 1], b[pos + 2], b[pos + 3]
                    pos += 4
                    largo = ((a & 15) << 12) + (c << 4) + (d >> 4) + 273
                    distancia = ((d & 15) << 8) + e + 1
                else:
                    c = b[pos + 1]
                    pos += 2
                    largo = (a >> 4) + 1
                    distancia = ((a & 15) << 8) + c + 1
                if distancia > len(salida):
                    raise FormatoMalo("LZ11: referencia antes del inicio")
                for _ in range(largo):
                    salida.append(salida[-distancia])
    except IndexError:
        raise FormatoMalo("LZ11 truncado") from None
    return bytes(salida[:tam])


def comprimir_lz11(b):
    """Comprime igual que USUM-Studio (y que la herramienta interna de eventos, de la que es copia): tabla de hash de
    3 bytes (·251), 64 candidatos, ventana de 4096 y coincidencias de hasta 65808 bytes.

    Compresses the same way as USUM-Studio (and the internal events tool, of which it is a copy): 3-byte hash table
    (·251), 64 candidates, 4096 window and matches of up to 65808 bytes."""
    if not b or len(b) > 256 * 1024 * 1024:
        raise FormatoMalo("tamaño no admitido para comprimir")
    out = bytearray()
    if len(b) < 0x1000000:
        out += struct.pack("<I", (len(b) << 8) | 0x11)
    else:
        out += struct.pack("<II", 0x11, len(b))
    cabezas = [-1] * 65536
    previo = [-1] * len(b)
    n = len(b)

    def hash3(p):
        return ((b[p] * 251 + b[p + 1]) * 251 + b[p + 2]) & 65535

    def recordar(p):
        if p + 2 < n:
            h = hash3(p)
            previo[p] = cabezas[h]
            cabezas[h] = p

    pos = 0
    while pos < n:
        flagpos = len(out)
        out.append(0)
        for bit in range(7, -1, -1):
            if pos >= n:
                break
            mejor = distancia = 0
            if pos + 2 < n:
                cand = cabezas[hash3(pos)]
                intentos = 0
                while cand >= 0 and intentos < 64:
                    if pos - cand > 4096:
                        break
                    limite = min(65808, n - pos)
                    largo = 0
                    while largo < limite and b[cand + largo] == b[pos + largo]:
                        largo += 1
                    if largo > mejor:
                        mejor, distancia = largo, pos - cand
                    if largo == limite:
                        break
                    cand = previo[cand]
                    intentos += 1
            if mejor < 3:
                out.append(b[pos])
                recordar(pos)
                pos += 1
                continue
            out[flagpos] |= 1 << bit
            distancia -= 1
            if mejor <= 16:
                out += bytes([((mejor - 1) << 4) | (distancia >> 8), distancia & 255])
            elif mejor <= 272:
                k = mejor - 17
                out += bytes([k >> 4, ((k << 4) | (distancia >> 8)) & 255, distancia & 255])
            else:
                k = mejor - 273
                out += bytes([0x10 | (k >> 12), (k >> 4) & 255, ((k << 4) | (distancia >> 8)) & 255,
                              distancia & 255])
            for _ in range(mejor):
                recordar(pos)
                pos += 1
    return bytes(out)


def decodificar_miembro(b):
    """Miembro de un GARC ya descomprimido. Un AMX (magia 0xF1E0 en +4) va
    siempre en bruto: su primer byte es el bajo del tamaño y puede valer 0x11 sin ser LZ11.

    Member of an already decompressed GARC. An AMX (magic 0xF1E0 at +4) is always
    raw: its first byte is the low byte of the size and may be 0x11 without being LZ11."""
    if len(b) >= 8 and struct.unpack_from("<H", b, 4)[0] == 0xF1E0:
        return bytes(b)
    return descomprimir_lz11(b)


# =====================================================================================
# Sección: GARC v6 (lectura por miembros y reescritura sin cargarlo entero en memoria)
# Section: GARC v6 (reading by members and rewriting without loading it all into memory)
# =====================================================================================

def _alinear(n, a):
    return (n + a - 1) // a * a


class Garc:
    """GARC v6 little-endian en disco (la misma lectura que la herramienta interna de eventos): prefijo (cabecera, FATO, FATB,
    FIMB) en memoria y los miembros leídos del fichero cuando se piden.

    GARC v6 little-endian on disk (the same reading as the internal events tool): prefix (header, FATO, FATB,
    FIMB) in memory and the members read from the file when requested."""

    def __init__(self, ruta):
        self.ruta = ruta
        with open(ruta, "rb") as f:
            h = f.read(36)
            if len(h) < 36 or h[:4] != b"CRAG" or struct.unpack_from("<I", h, 4)[0] != 36 \
                    or struct.unpack_from("<HH", h, 8) != (0xFEFF, 0x600):
                raise FormatoMalo(f"no es un GARC v6 little-endian: {ruta}")
            self.inicio_datos = struct.unpack_from("<I", h, 16)[0]
            self.alineacion = struct.unpack_from("<I", h, 32)[0]
            f.seek(0, 2)
            if f.tell() != struct.unpack_from("<I", h, 20)[0]:
                raise FormatoMalo(f"el tamaño del GARC no cuadra con su cabecera: {ruta}")
            f.seek(0)
            self.prefijo = bytearray(f.read(self.inicio_datos))
        p = self.prefijo
        if self.alineacion == 0 or p[36:40] != b"OTAF":
            raise FormatoMalo(f"GARC sin tabla FATO o con alineación 0: {ruta}")
        cuenta = struct.unpack_from("<H", p, 36 + 8)[0]
        self.fatb = 36 + struct.unpack_from("<I", p, 36 + 4)[0]
        if p[self.fatb:self.fatb + 4] != b"BTAF":
            raise FormatoMalo(f"GARC sin tabla FATB: {ruta}")
        self.bmif = self.fatb + struct.unpack_from("<I", p, self.fatb + 4)[0]
        if p[self.bmif:self.bmif + 4] != b"BMIF" or self.bmif + 12 != self.inicio_datos:
            raise FormatoMalo(f"GARC sin BMIF justo antes de los datos: {ruta}")
        # entradas[i]: por cada subfichero, (posición del registro, inicio, fin, tamaño)
        # entradas[i]: for each subfile, (record position, start, end, size)
        self.entradas = []
        for i in range(cuenta):
            reg = self.fatb + 12 + struct.unpack_from("<I", p, 36 + 12 + 4 * i)[0]
            mascara = struct.unpack_from("<I", p, reg)[0]
            entrada = {}
            for sub in range(32):
                if mascara & (1 << sub):
                    entrada[sub] = (reg,) + struct.unpack_from("<III", p, reg + 4)
                    reg += 12
            self.entradas.append(entrada)

    def bruto(self, i, sub=0, f=None):
        """Bytes del miembro i (subfichero sub), tal cual están en el GARC. Con «f» abierto, lo reutiliza.

        Bytes of member i (subfile sub), exactly as they are in the GARC. With «f» open, it reuses it."""
        _reg, inicio, _fin, tam = self.entradas[i][sub]
        if f is None:
            with open(self.ruta, "rb") as g:
                g.seek(self.inicio_datos + inicio)
                return g.read(tam)
        f.seek(self.inicio_datos + inicio)
        return f.read(tam)

    def decodificado(self, i, sub=0):
        """Miembro i ya descomprimido.

        Member i already decompressed."""
        return decodificar_miembro(self.bruto(i, sub))


def reescribir_garc(garc, destino, reemplazos):
    """Escribe en «destino» (que no debe existir) el GARC con los miembros de «reemplazos» {i: bytes} cambiados en su
    subfichero 0. Mismo orden, mismo prefijo, inicio/fin/tamaño recalculados, relleno 0xFF hasta la alineación, +24
    mayor con relleno, +28 mayor sin relleno, +20 total y BMIF+8 tamaño de los datos: lo mismo que
    USUM-Studio (archive.cpp:227-273) y la herramienta interna de eventos. Copia el resto por miembros, sin cargarlo entero.

    Writes to «destino» (which must not exist) the GARC with the members of «reemplazos» {i: bytes} replaced in their
    subfile 0. Same order, same prefix, start/end/size recalculated, 0xFF padding up to alignment, +24
    largest with padding, +28 largest without padding, +20 total and BMIF+8 data size: the same as
    USUM-Studio (archive.cpp:227-273) and the internal events tool. Copies the rest member by member, without loading it all."""
    for i in reemplazos:
        if not (0 <= i < len(garc.entradas) and 0 in garc.entradas[i]):
            raise FormatoMalo(f"miembro {i} fuera de rango")
    prefijo = bytearray(garc.prefijo)
    struct.pack_into("<II", prefijo, 24, 0, 0)
    fin = 0
    for i, entrada in enumerate(garc.entradas):
        for sub, (reg, _ini, _fin, tam) in sorted(entrada.items()):
            if sub == 0 and i in reemplazos:
                tam = len(reemplazos[i])
            relleno = _alinear(tam, garc.alineacion)
            struct.pack_into("<III", prefijo, reg + 4, fin, fin + relleno, tam)
            fin += relleno
            struct.pack_into("<I", prefijo, 24, max(struct.unpack_from("<I", prefijo, 24)[0], relleno))
            struct.pack_into("<I", prefijo, 28, max(struct.unpack_from("<I", prefijo, 28)[0], tam))
    struct.pack_into("<I", prefijo, 20, len(prefijo) + fin)
    struct.pack_into("<I", prefijo, garc.bmif + 8, fin)
    with open(garc.ruta, "rb") as origen, open(destino, "xb") as f:
        f.write(prefijo)
        for i, entrada in enumerate(garc.entradas):
            for sub in sorted(entrada):
                datos = reemplazos[i] if (sub == 0 and i in reemplazos) else garc.bruto(i, sub, origen)
                f.write(datos)
                f.write(b"\xff" * (_alinear(len(datos), garc.alineacion) - len(datos)))


def garc_anadir_datos(d, nuevos):
    """Copia de un GARC v6 (en memoria) con miembros añadidos al final, cada uno con un subfichero. Sin miembros
    nuevos, el resultado es igual byte a byte al original. Solo admite GARC con un subfichero por miembro.

    Copy of a GARC v6 (in memory) with members appended at the end, each with one subfile. With no new
    members, the result is byte-for-byte identical to the original. Only supports GARCs with one subfile per member."""
    if d[:4] != b"CRAG" or struct.unpack_from("<HH", d, 8) != (0xFEFF, 0x600):
        raise FormatoMalo("no es un GARC v6")
    inicio, _tam, mayor_r, mayor_s, alineacion = struct.unpack_from("<IIIII", d, 0x10)
    n = struct.unpack_from("<H", d, 0x24 + 8)[0]
    fatb = 0x24 + struct.unpack_from("<I", d, 0x24 + 4)[0]
    # Solo vale para GARC con un subfichero por miembro: registros de 16 B y FATO de 16 en 16.
    # Only valid for GARC with one subfile per member: 16 B records and FATO in steps of 16.
    tam_fatb, n_fatb = struct.unpack_from("<II", d, fatb + 4)
    regs = [d[fatb + 12 + 16 * i:fatb + 12 + 16 * (i + 1)] for i in range(n)]
    if tam_fatb != 12 + 16 * n or n_fatb != n or any(struct.unpack_from("<I", r)[0] != 1 for r in regs):
        raise FormatoMalo("hay miembros con varios subficheros; no está admitido")
    if struct.unpack_from(f"<{n}I", d, 0x24 + 12) != tuple(16 * i for i in range(n)):
        raise FormatoMalo("la tabla FATO no es la esperada")
    datos = bytearray(d[inicio:])
    for bloque in nuevos:
        relleno = (-len(bloque)) % alineacion
        regs.append(struct.pack("<4I", 1, len(datos), len(datos) + len(bloque) + relleno, len(bloque)))
        datos += bloque + b"\xff" * relleno
        mayor_r, mayor_s = max(mayor_r, len(bloque) + relleno), max(mayor_s, len(bloque))
    total = n + len(nuevos)
    fato = (b"OTAF" + struct.pack("<IHH", 12 + 4 * total, total, 0xFFFF)
            + struct.pack(f"<{total}I", *(16 * i for i in range(total))))
    fatb_nuevo = b"BTAF" + struct.pack("<II", 12 + 16 * total, total) + b"".join(regs)
    bmif = b"BMIF" + struct.pack("<II", 12, len(datos))
    nuevo_inicio = 0x24 + len(fato) + len(fatb_nuevo) + len(bmif)
    cab = bytearray(d[:0x24])
    struct.pack_into("<IIIII", cab, 0x10, nuevo_inicio, nuevo_inicio + len(datos), mayor_r, mayor_s, alineacion)
    return bytes(cab) + fato + fatb_nuevo + bmif + bytes(datos)


def leer_bl(datos):
    """Partes de un paquete BL (cabecera: «BL», u16 n, n+1 desplazamientos).

    Parts of a BL package (header: «BL», u16 n, n+1 offsets)."""
    if datos[:2] != b"BL":
        raise FormatoMalo("no es un paquete BL")
    n = struct.unpack_from("<H", datos, 2)[0]
    desp = struct.unpack_from(f"<{n + 1}I", datos, 4)
    if desp[-1] != len(datos):
        raise FormatoMalo("el último desplazamiento del BL no coincide con el tamaño")
    return [bytes(datos[desp[i]:desp[i + 1]]) for i in range(n)]


# =====================================================================================
# Sección: iconos de la Pokédex (a/2/7/3) desde los retratos de a/2/4/4
# Section: Pokédex icons (a/2/7/3) from the a/2/4/4 portraits
# =====================================================================================
# La página de arriba de la lista usa texturas de a/2/7/3: BFLIM de 256×256 en ETC1A4 con LZ11. Para las especies
# añadidas se aprovechan los retratos de a/2/4/4 del mod (misma codificación de color a 128×128), traspuestos y
# centrados en un BFLIM de 256×256. a/2/7/7: 8 B por retrato (u16 especie, u16 forma, u16 variocolor, u16 sexo).
# The top page of the list uses textures from a/2/7/3: 256×256 BFLIM in ETC1A4 with LZ11. For the added
# species, the mod's a/2/4/4 portraits are reused (same color encoding at 128×128), transposed and
# centered in a 256×256 BFLIM. a/2/7/7: 8 B per portrait (u16 species, u16 form, u16 variocolor, u16 gender).

def retratos_por_especie(tabla_a277, especies):
    """Por cada especie, el índice en a/2/4/4 del primer retrato de su forma 0 sin variocolor ({especie: índice}).

    For each species, the index in a/2/4/4 of the first portrait of its form 0 without a shiny variant ({especie: índice})."""
    res = {}
    for i in range(0, len(tabla_a277), 8):
        especie, forma, vario, _ = struct.unpack_from("<HHHH", tabla_a277, i)
        if especie in especies and forma == 0 and vario == 0 and especie not in res:
            res[especie] = i // 8
    return res


def _posicion_bloque(bx, by, bloques):
    """Desplazamiento de un bloque ETC1A4 de 4×4 en una textura: la consola los guarda en losetas de
    8×8 por filas y, dentro de cada una, 4 bloques en orden (0,0), (4,0), (0,4), (4,4).

    Offset of a 4×4 ETC1A4 block in a texture: the console stores them in 8×8 tiles
    row by row and, within each one, 4 blocks in order (0,0), (4,0), (0,4), (4,4)."""
    return ((by // 2 * (bloques // 2) + bx // 2) * 4 + (bx & 1) + (by & 1) * 2) * 16


def _trasponer_bloque(bloque):
    """Traspone un bloque ETC1A4 de 16 B: 8 B de alfa (4 bits por píxel, u64) y 8 B de ETC1 (u64). El píxel
    (x, y) pasa a (y, x) y el bit de giro cambia (izquierda/derecha pasa a arriba/abajo). Sin pérdida.

    Transposes a 16 B ETC1A4 block: 8 B of alpha (4 bits per pixel, u64) and 8 B of ETC1 (u64). Pixel
    (x, y) becomes (y, x) and the flip bit changes (left/right becomes top/bottom). Lossless."""
    alfa, etc = struct.unpack("<QQ", bloque)
    nuevo_alfa = 0
    bajos = etc & 0xFFFFFFFF
    nuevos_bajos = 0
    for x in range(4):
        for y in range(4):
            nuevo_alfa |= ((alfa >> (4 * (x * 4 + y))) & 0xF) << (4 * (y * 4 + x))
            for mapa in (0, 16):
                nuevos_bajos |= ((bajos >> (mapa + x * 4 + y)) & 1) << (mapa + y * 4 + x)
    altos = (etc >> 32) ^ 1
    return struct.pack("<QQ", nuevo_alfa, (altos << 32) | nuevos_bajos)


def centrar_traspuesto(datos, lado=128, lado_final=256):
    """Textura ETC1A4 de lado_final con la de entrada traspuesta y centrada; el resto, transparente.
    Medido: en esta página el juego enseña la textura traspuesta respecto a como se decodifica, y los
    retratos están derechos. Con 256×256 el retrato sale a tamaño real, nítido, y ocupa lo mismo en
    memoria que las demás imágenes de a/2/7/3.

    ETC1A4 texture of lado_final with the input one transposed and centered; the rest, transparent.
    Measured: on this page the game shows the texture transposed relative to how it is decoded, and the
    portraits are upright. At 256×256 the portrait appears at actual size, sharp, and takes the same
    memory as the other images in a/2/7/3."""
    bloques, finales = lado // 4, lado_final // 4
    margen = (finales - bloques) // 2
    salida = bytearray(finales * finales * 16)
    for by in range(bloques):
        for bx in range(bloques):
            o = _posicion_bloque(bx, by, bloques)
            d = _posicion_bloque(by + margen, bx + margen, finales)
            salida[d:d + 16] = _trasponer_bloque(datos[o:o + 16])
    return bytes(salida)


def flim_desde_retrato(retrato):
    """Convierte un retrato de a/2/4/4 (cabecera de 0x80 B y 128×128 en ETC1A4) en un BFLIM de 256×256.

    Converts a portrait from a/2/4/4 (0x80 B header and 128×128 in ETC1A4) into a 256×256 BFLIM."""
    if len(retrato) != TAM_RETRATO or retrato[8:15] != b"texture":
        raise FormatoMalo("el retrato no tiene el formato esperado")
    ancho, alto, formato = struct.unpack_from("<HHH", retrato, 0x68)
    if (ancho, alto, formato) != (128, 128, 0x2B):
        raise FormatoMalo(f"retrato de {ancho}x{alto} en formato {formato:#x}")
    datos = centrar_traspuesto(retrato[0x80:])
    # Pie de BFLIM, igual que el de a/2/7/3: cabecera FLIM (0x14) y bloque imag (0x14)
    # BFLIM footer, same as the one in a/2/7/3: FLIM header (0x14) and imag block (0x14)
    pie = (b"FLIM" + struct.pack("<HHIII", 0xFEFF, 0x14, 0x07020100, len(datos) + 0x28, 1)
           + b"imag" + struct.pack("<IHHHBBI", 0x10, 256, 256, 0x80, 0x0B, 0x08, len(datos)))
    return datos + pie


def iconos_de_retratos(a244, tabla_a277, especies):
    """Miembros nuevos de a/2/7/3 (BFLIM comprimidos con LZ11), uno por especie y en ese orden, sacados del primer
    retrato de su forma 0 sin variocolor en a/2/4/4 (un Garc). Se niega si alguna especie no tiene retrato.

    New members of a/2/7/3 (BFLIMs compressed with LZ11), one per species and in that order, taken from the first
    portrait of its form 0 without variocolor in a/2/4/4 (a Garc). Refuses if any species has no portrait."""
    retratos = retratos_por_especie(tabla_a277, set(especies))
    faltan = [e for e in especies if e not in retratos]
    if faltan:
        raise FormatoMalo(f"especies sin retrato en a/2/4/4: {faltan[:10]}")
    nuevos = []
    with open(a244.ruta, "rb") as f:
        for especie in especies:
            retrato = decodificar_miembro(a244.bruto(retratos[especie], 0, f))
            nuevos.append(comprimir_lz11(flim_desde_retrato(retrato)))
    return nuevos


def deducir_iconos(base, resultado, a124):
    """Especies de las imágenes que el resultado (a/2/7/3) añade a la base, en orden, sacadas de la parte 12 de a/1/2/4
    del mod montado: cada especie añadida apunta a 1 imagen, la suya. Devuelve la lista o lanza FormatoMalo.

    Species of the images that the result (a/2/7/3) adds to the base, in order, taken from part 12 of a/1/2/4
    of the assembled mod: each added species points to 1 image, its own. Returns the list or raises FormatoMalo."""
    n0, n1 = len(Garc(base).entradas), len(Garc(resultado).entradas)
    if n1 <= n0:
        raise FormatoMalo("el resultado no añade miembros a la base")
    g = Garc(a124)
    if len(g.entradas) != 1:
        raise FormatoMalo("a/1/2/4 no tiene un solo miembro")
    partes = leer_bl(g.decodificado(0))
    p12 = partes[PARTE_IMAGENES_A124]
    cabecera = struct.unpack_from("<H", p12, 2)[0]
    por_indice = {}
    for especie in range(cabecera + 1):
        cuantas, primera = struct.unpack_from("<HH", p12, 4 + 4 * especie)
        if cuantas and primera >= n0:
            if cuantas != 1 or primera in por_indice:
                raise FormatoMalo(f"la especie {especie} no apunta a una sola imagen nueva propia")
            por_indice[primera] = especie
    if sorted(por_indice) != list(range(n0, n1)):
        raise FormatoMalo("las imágenes nuevas de a/2/7/3 no son justo las que nombra a/1/2/4")
    return [por_indice[i] for i in range(n0, n1)]


# =====================================================================================
# Sección: contenedores de Game Freak y recursos de personaje (copia de la herramienta interna de eventos)
# Section: Game Freak containers and character resources (copy of the internal events tool)
# =====================================================================================

class Contenedor:
    """Contenedor «AC», «CP», «CM»…: etiqueta, partes y bytes originales (formats/container.cpp).

    Container «AC», «CP», «CM»…: tag, parts and original bytes (formats/container.cpp)."""

    def __init__(self, b, etiqueta=None):
        if len(b) < 8:
            raise FormatoMalo("contenedor demasiado corto")
        self.etiqueta = bytes(b[:2])
        if etiqueta and self.etiqueta.decode("latin-1") != etiqueta:
            raise FormatoMalo(f"se esperaba un contenedor {etiqueta}")
        cuenta = struct.unpack_from("<H", b, 2)[0]
        tabla = 4 + 4 * (cuenta + 1)
        inicio = struct.unpack_from("<I", b, 4)[0]
        if inicio < tabla:
            raise FormatoMalo("el contenedor pisa su tabla")
        self.partes = []
        for i in range(cuenta):
            fin = struct.unpack_from("<I", b, 8 + 4 * i)[0]
            if fin < inicio:
                raise FormatoMalo("desplazamientos desordenados")
            self.partes.append(bytes(b[inicio:fin]))
            inicio = fin
        if inicio != len(b):
            raise FormatoMalo("el contenedor tiene bytes sobrantes (container.cpp:22)")
        self.original = bytes(b)

    def escribir(self, alineacion=4):
        """container.cpp:26-48: si nada cambió y los desplazamientos ya estaban alineados, devuelve el original;
        si no, lo reconstruye alineando cada parte.

        container.cpp:26-48: if nothing changed and the offsets were already aligned, returns the original;
        otherwise, rebuilds it by aligning each part."""
        if self.original:
            viejo = Contenedor(self.original)
            compatible = all(struct.unpack_from("<I", self.original, 4 + 4 * i)[0] % alineacion == 0
                             for i in range(len(viejo.partes) + 1))
            if compatible and viejo.etiqueta == self.etiqueta and viejo.partes == self.partes:
                return self.original
        b = bytearray(_alinear(4 + 4 * (len(self.partes) + 1), alineacion))
        b[0:2] = self.etiqueta
        struct.pack_into("<H", b, 2, len(self.partes))
        for i, parte in enumerate(self.partes):
            struct.pack_into("<I", b, 4 + 4 * i, len(b))
            b += parte
            b += bytes(_alinear(len(b), alineacion) - len(b))
        struct.pack_into("<I", b, 4 + 4 * len(self.partes), len(b))
        return bytes(b)


def modelos_cargados(ac):
    """Modelos de personaje que carga un área: cada parte del AC es un CP cuyo primer fichero es el número del modelo
    en texto (overworld_document.cpp:628-630).

    Character models that an area loads: each part of the AC is a CP whose first file is the model number
    as text (overworld_document.cpp:628-630)."""
    salida = []
    for parte in Contenedor(ac, "AC").partes:
        nombre = Contenedor(parte, "CP").partes[0]
        salida.append(int(nombre.split(b"\0")[0].decode("ascii")))
    return salida


def anadir_personaje(ac, modelo, personajes):
    """El AC con el recurso del modelo añadido al final si no estaba (overworld_document.cpp:943-955): CP con el número
    en texto y el CM del modelo sacado de a/2/0/0 (un Garc), alineado a 128 como Studio. Si ya estaba, igual.

    The AC with the model resource appended at the end if it was not there (overworld_document.cpp:943-955): CP with the number
    as text and the model's CM taken from a/2/0/0 (a Garc), aligned to 128 like Studio. If it was already there, unchanged."""
    if modelo in modelos_cargados(ac):
        return ac
    if not 1 < modelo < len(personajes.entradas):
        raise FormatoMalo(f"el modelo {modelo} no está en a/2/0/0")
    datos = personajes.decodificado(modelo)
    Contenedor(datos, "CM")
    cp = Contenedor(b"CP" + bytes(2) + (8).to_bytes(4, "little"))   # CP vacío que se rellena
                                                                    # Empty CP to be filled in
    cp.original = b""
    cp.partes = [str(modelo).encode("ascii"), datos]
    lista = Contenedor(ac, "AC")
    lista.partes.append(cp.escribir(ALINEACION_PERSONAJES))
    return lista.escribir(ALINEACION_PERSONAJES)


def area_con_personajes(bruto_base, modelos, personajes):
    """Miembro AC de la base con los modelos añadidos, comprimido con LZ11 como Studio.

    AC member of the base with the models added, compressed with LZ11 like Studio."""
    ac = decodificar_miembro(bruto_base)
    for m in modelos:
        ac = anadir_personaje(ac, m, personajes)
    return comprimir_lz11(ac)


def deducir_personajes(base, resultado, a200):
    """Miembros del resultado (a/0/8/3) que son el AC de la base con recursos de personaje añadidos al final, comprimido
    como Studio: [{"miembro": i, "modelos": [...]}]. Los demás cambios se quedan para el parche.

    Members of the result (a/0/8/3) that are the base's AC with character resources appended at the end, compressed
    like Studio: [{"miembro": i, "modelos": [...]}]. The other changes are left for the patch."""
    gb, gr, pers = Garc(base), Garc(resultado), Garc(a200)
    if len(gb.entradas) != len(gr.entradas):
        raise FormatoMalo("la base y el resultado no tienen los mismos miembros")
    salida = []
    with open(base, "rb") as fb, open(resultado, "rb") as fr:
        for i in range(len(gb.entradas)):
            if set(gb.entradas[i]) != {0} or set(gr.entradas[i]) != {0}:
                continue
            rb, rr = gb.bruto(i, 0, fb), gr.bruto(i, 0, fr)
            if rb == rr or rb[:1] != b"\x11" or rr[:1] != b"\x11":
                continue
            db, dr = descomprimir_lz11(rb), descomprimir_lz11(rr)
            if db[:2] != b"AC" or dr[:2] != b"AC":
                continue
            antes, despues = modelos_cargados(db), modelos_cargados(dr)
            if len(despues) <= len(antes) or despues[:len(antes)] != antes:
                continue
            nuevos = despues[len(antes):]
            if area_con_personajes(rb, nuevos, pers) == rr:
                salida.append({"miembro": i, "modelos": nuevos})
    return salida


# =====================================================================================
# Sección: construir el intermedio de una receta
# Section: build a recipe's intermediate
# =====================================================================================

# Errores de leer datos que no tienen la forma esperada (fuera de rango, cortos, texto raro): salen como FormatoMalo,
# con mensaje y sin traza, igual que los que ya se miran a propósito
# Errors from reading data that does not have the expected shape (out of range, too short, odd text): they come out as FormatoMalo,
# with a message and no traceback, just like the ones already checked on purpose
_ERRORES_DE_DATOS = (struct.error, IndexError, KeyError, UnicodeDecodeError, ValueError)


def _sin_traza(funcion):
    """Envuelve una función de receta para que cualquier error de datos salga como FormatoMalo.

    Wraps a recipe function so that any data error comes out as FormatoMalo."""
    def envuelta(*args, **kwargs):
        try:
            return funcion(*args, **kwargs)
        except FormatoMalo:
            raise
        except _ERRORES_DE_DATOS as e:
            raise FormatoMalo(f"datos con una forma inesperada ({type(e).__name__}: {e})") from None
    envuelta.__name__, envuelta.__doc__ = funcion.__name__, funcion.__doc__
    return envuelta


deducir_iconos = _sin_traza(deducir_iconos)
deducir_personajes = _sin_traza(deducir_personajes)


@_sin_traza
def construir(tipo, base, destino, parametros, entradas):
    """Escribe en «destino» (que no debe existir) el intermedio de la receta «tipo» a partir de la base del jugador y
    de sus ficheros de «entradas» ({nombre: ruta}). Los parámetros salen del manifiesto.

    Writes to «destino» (which must not exist) the intermediate of recipe «tipo» from the player's base and
    its «entradas» files ({nombre: ruta}). The parameters come from the manifest."""
    if tipo == RECETA_ICONOS:
        with open(base, "rb") as f:
            d = f.read()
        tabla = Garc(entradas["a277"]).bruto(0)
        nuevos = iconos_de_retratos(Garc(entradas["a244"]), tabla, parametros["especies"])
        with open(destino, "xb") as f:
            f.write(garc_anadir_datos(d, nuevos))
    elif tipo == RECETA_PERSONAJES:
        g, pers = Garc(base), Garc(entradas["a200"])
        reemplazos = {}
        with open(base, "rb") as f:
            for m in parametros["miembros"]:
                # El manifiesto solo dice que es un entero: aquí se mira que el miembro exista en la base
                # The manifest only says it is an integer: here we check that the member exists in the base
                if not (0 <= m["miembro"] < len(g.entradas) and 0 in g.entradas[m["miembro"]]):
                    raise FormatoMalo(f"el miembro {m['miembro']} no está en la base")
                reemplazos[m["miembro"]] = area_con_personajes(g.bruto(m["miembro"], 0, f), m["modelos"], pers)
        reescribir_garc(g, destino, reemplazos)
    else:
        raise FormatoMalo(f"receta desconocida: {tipo!r}")


# Entradas que necesita cada receta: nombre -> (de dónde sale, ruta en el volcado o en el mod)
# Inputs each recipe needs: name -> (where it comes from, path in the dump or in the mod)
ENTRADAS = {
    RECETA_ICONOS: {"a244": ("mod", "romfs/a/2/4/4"), "a277": ("mod", "romfs/a/2/7/7")},
    RECETA_PERSONAJES: {"a200": ("volcado", "romfs/a/2/0/0")},
}


def parametros_validos(tipo, parametros):
    """¿Los parámetros del manifiesto tienen la forma que espera la receta?

    Do the manifest parameters have the shape the recipe expects?"""
    def entero(v, minimo, maximo):
        return isinstance(v, int) and not isinstance(v, bool) and minimo <= v <= maximo

    if not isinstance(parametros, dict):
        return False
    if tipo == RECETA_ICONOS:
        especies = parametros.get("especies")
        return (set(parametros) == {"especies"} and isinstance(especies, list) and especies
                and all(entero(e, 1, 0xFFFF) for e in especies) and len(set(especies)) == len(especies))
    if tipo == RECETA_PERSONAJES:
        miembros = parametros.get("miembros")
        if set(parametros) != {"miembros"} or not isinstance(miembros, list) or not miembros:
            return False
        vistos = set()
        for m in miembros:
            if not isinstance(m, dict) or set(m) != {"miembro", "modelos"} or not entero(m["miembro"], 0, 0xFFFF):
                return False
            if m["miembro"] in vistos or not isinstance(m["modelos"], list) or not m["modelos"] \
                    or not all(entero(x, 2, 0xFFFF) for x in m["modelos"]):
                return False
            vistos.add(m["miembro"])
        return True
    return False
