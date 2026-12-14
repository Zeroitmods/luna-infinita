# Cómo instalar Luna Infinita

Este kit **no trae el juego** ni el mod en el que se apoya. Trae solo **parches**: las diferencias entre los ficheros originales y los del hack. Para que funcione, tú pones tu propio juego y tu propia copia del mod, y el kit monta el hack a partir de ellos. Si algo no cuadra, no toca nada.

Hack hecho por ZeroitMods. Versión: Luna Infinita 0.2. Las categorías y descripciones de la Pokédex que añade el hack son textos propios, no los oficiales. Más información, créditos y aviso de IA en `README.md`.

## Qué necesitas

1. **Tu cartucho de Ultraluna, volcado por ti.** Tiene que ser la **versión 1.0** (la del cartucho, sin actualizar). El volcado se hace con una 3DS con **GodMode9**: es tu copia de tu juego. Aquí no hay enlaces a ROM ni los habrá. Si en Azahar tienes instalada la actualización de Ultraluna, desinstálala: el mod Expansion es para la 1.0.
2. **El mod «Pokémon USUM Expansion»**, bajado de su sitio oficial, en esta versión exacta:
   - El código del commit `596e6b9a09ef74ded99452f1470a92cbc905d362`. Zip de ese commit: https://github.com/TheSomewhatUnknownGuy/PokemonUSUMExpansion/archive/596e6b9a09ef74ded99452f1470a92cbc905d362.zip
   - El fichero de modelos **v1.42** (se llama `4`; va en `romfs\a\0\9\4`), del enlace de la ficha oficial del mod en GameBanana: https://gamebanana.com/wips/102511. Mide 2.266.714.724 bytes.
   Con otra versión, el kit lo detecta y no sigue.
3. **Python 3** (3.8 o más nuevo) instalado en Windows.
4. **xdelta3 versión 3.2.2**, de su release oficial en GitHub: https://github.com/jmacd/xdelta/releases/tag/v3.2.2. Baja `xdelta3-3.2.2-windows-x86_64.zip`, descomprímelo y copia `xdelta3.exe` en la carpeta de este kit, al lado de `aplicar.bat`.
5. **Azahar** (el emulador) para jugar. En una 3DS de verdad (con Luma3DS) no se ha probado todavía.
6. Unos **5 GB libres**: el resultado ocupa 2,3 GB, casi todo por los modelos del mod.

## Paso 1. Sacar el romfs de tu volcado

El kit necesita los ficheros del juego sin empaquetar (la carpeta `romfs`, con dentro `a\` y los `.cro`).

- **Con Azahar** (probado con la 2126.2): pon tu juego en la lista de juegos (por ejemplo, con «Agregar nueva carpeta de aplicaciones» apuntando a la carpeta donde tienes el `.3ds` o el `.cxi`). Haz clic derecho sobre él y elige «Volcar RomFS» («Dump RomFS» si tienes Azahar en inglés). Tarda de unos segundos a algún minuto y, al terminar, Azahar abre la carpeta del resultado: `dump\romfs\00040000001B5100\`, dentro de la carpeta de usuario de Azahar. **Esa carpeta es la `romfs` que le das al kit** (la que tiene `a\` y los `.cro` dentro; en la línea de órdenes, `--volcado`). Saca siempre el juego original, aunque tengas mods puestos en Azahar. Se ha probado con el juego en una carpeta de la lista y con el juego instalado dentro de Azahar (la entrada de «Títulos Instalados»). Si Azahar dice que no puede volcarlo, usa GodMode9.
- **Con GodMode9 o las herramientas de 3DS de siempre:** si tienes el volcado como `.cia` o `.3ds` sin cifrar, sácale el romfs con la herramienta que uses habitualmente.

Comprueba que dentro de esa carpeta hay `a\0\8\3` y `Zukan.cro`. Si el romfs no es el de la 1.0 original, el kit lo detecta en el paso 3 y no sigue.

## Paso 2. Preparar el mod

1. Descomprime el zip del mod. Dentro está la carpeta `UltraMoon_ExpansionNoModelAndEncounterFile`.
2. El fichero de modelos `4` puedes dejarlo donde quieras: el kit te lo pregunta. Si prefieres, ponlo en `UltraMoon_ExpansionNoModelAndEncounterFile\romfs\a\0\9\4` como dice el mod.

No hace falta tocar nada más del mod.

## Paso 3. Aplicar

1. Haz doble clic en `aplicar.bat`.
2. Te pregunta, una a una:
   - la carpeta `romfs` de tu volcado (paso 1);
   - la carpeta del mod descomprimido (paso 2; vale la del zip o la de `UltraMoon_...`);
   - el fichero de modelos `4`, si no lo pusiste dentro del mod;
   - una **carpeta nueva y vacía** donde dejar el resultado (por ejemplo, `C:\Luna Infinita`).
3. Puedes arrastrar cada carpeta a la ventana en vez de escribirla.

Lo que hace:

- Primero **comprueba** que tu juego es la v1.0 y que tu mod es la versión exacta, fichero a fichero, con su huella (SHA-256). Si algo no cuadra, te dice qué y **no escribe nada**.
- Después monta el hack en la carpeta nueva: copia lo que es igual que el mod y aplica los parches a lo demás. Algunas piezas (las imágenes de la lista de la Pokédex y los personajes de algunas zonas) las fabrica en tu PC a partir de tu juego y de tu mod, en vez de traerlas el kit: por eso tarda unos 2 minutos.
- Al final **comprueba cada fichero** del resultado. Si uno no sale exacto, lo deshace.
- **Nunca cambia tus ficheros**: tu volcado y tu mod quedan como estaban.

Si prefieres la línea de órdenes:

```
python parches.py aplicar --volcado "D:\Ultraluna\romfs" --mod "D:\Expansion" --modelos "D:\Expansion\4" --salida "C:\Luna Infinita"
```

Para mirar solo si tu juego y tu mod valen, sin montar nada:

```
python parches.py comprobar --volcado "D:\Ultraluna\romfs" --mod "D:\Expansion" --modelos "D:\Expansion\4"
```

## Paso 4. Instalar en Azahar

1. En la carpeta de resultado tienes una carpeta que se llama `00040000001B5100`.
2. En Azahar, haz clic derecho sobre Ultraluna y elige «Open» y luego «Mods Location» (puede salir traducido: abrir la carpeta de mods). Se abre `...\load\mods\00040000001B5100\`.
3. Si esa carpeta ya tenía algo (por ejemplo, el mod Expansion solo), guárdalo en otro sitio y déjala vacía.
4. Copia **dentro** de ella todo lo que hay en tu `00040000001B5100` (las carpetas `exefs`, `romfs` y `SpritesCredits` y el fichero `README.txt`).
5. Arranca el juego desde tu volcado de siempre.

**Partidas:** haz copia de tu partida antes de jugar con el hack. Una partida del hack puede no servir con el juego sin el hack.

## Si algo falla

- «el contenido no es el esperado»: ese fichero de tu juego o de tu mod es de otra versión. Revisa que el juego sea la 1.0 sin actualizar y que el mod sea el commit y los modelos de arriba.
- «falta …»: no encuentra un fichero. Revisa que has elegido la carpeta `romfs` correcta y la del mod.
- «no encuentro xdelta3»: falta `xdelta3.exe` al lado de `aplicar.bat`.
- «hace falta xdelta3 3.2.2»: tienes otra versión de xdelta3.
- «la carpeta de salida ya existe y no está vacía»: elige una carpeta nueva.
