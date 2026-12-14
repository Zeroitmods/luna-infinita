# Luna Infinita 0.2

*(English below)*

## Español

**Luna Infinita** es un hack de fans de **Pokémon Ultraluna** (3DS) hecho por **ZeroitMods**. Se apoya en el mod **USUM Expansion** y añade a Alola las generaciones 1 a 9 para capturar, una Pokédex hasta la 1025 y una **segunda vuelta** tras la Liga con revanchas mucho más duras.

Este repositorio tiene **solo el kit de parches**: no hay ninguna ROM, ni ficheros del juego, ni modelos ni ficheros del mod Expansion. Tú pones tu propio volcado del juego y tu copia del mod, y el kit monta el hack en tu PC. Es gratis y lo seguirá siendo.

> **Aviso de IA:** este hack se ha hecho con ayuda de IA generativa (código de las herramientas, scripts de eventos, textos y traducciones).

### Qué trae

- **Generaciones 1 a 9 capturables, repartidas por Alola.** Especies nuevas en la hierba, el agua y las llamadas de auxilio (SOS) de las cuatro islas. Tras la Liga aparecen más: las 20 especies paradoja, iniciales de otras regiones, Gible, Vanillite y los iniciales de Alola.
- **Pokédex hasta la 1025, con hábitat.** La lista llega hasta Pecharunt y el mapa de hábitat enseña dónde sale cada especie con el reparto nuevo. Las categorías y descripciones que añade el hack son **textos propios** en los 10 idiomas del juego, no los oficiales.
- **Legendarios, singulares y ultraentes en combates únicos.** Después de la Liga, **19 personajes** repartidos por Alola te ofrecen **58 combates únicos** (con menú cuando dan más de uno), a nivel 60. Por ejemplo, Arceus en el Altar de la Luna o los legendarios de cada Ultraumbral. Si huyes o lo debilitas, vuelve a salir hasta que lo captures.
- **Segunda vuelta de la Liga en tres dificultades.** Un personaje nuevo en el centro de Ciudad Hauoli te deja elegir (y cambiar cuando quieras):
  - **Normal:** las revanchas de siempre del juego.
  - **Difícil** y **Extrema:** equipos nuevos de nivel 60 a 100, con megaevoluciones y movimientos Z, y la IA más alta.
  - **Revanchas de los capitanes y los kahunas**, cada uno con un personaje nuevo al lado del original, y el **Alto Mando y Tilo** (defensa del título) en Difícil y Extrema, en orden.
  - **Premios:** Chapas Doradas, megapiedras y huevos con 3 IV perfectos (con habilidad oculta en Extrema) la primera vez, y un premio pequeño en cada repetición.
- **Formas regionales y variedades.** Las formas regionales que trae el mod y, además, los sabores de Alcremie, los plumajes de Squawkabilly, las formas de Tatsugiri, Sinistea y Poltchageist auténticos, Gimmighoul andante, Indeedee hembra y Ursaluna Luna Carmesí salvajes. Zarude papá, Calyrex jinete glacial y Enamorus tótem, en combate único.
- **Evoluciones por nivel.** Las que piden intercambio, objetos o métodos que no existen en la generación 7 pasan a ser por nivel, para jugar sin nadie más (por ejemplo, Onix evoluciona a Steelix al 45, Kingambit al 60 y Porygon-Z al 53). Las formas regionales evolucionan a una forma que existe.
- **Fósiles.** La tienda de fósiles de Ciudad Konikoni vende los 10 fósiles de Ultrasol y Ultraluna, y los fósiles de Galar se regalan en el laboratorio de la Ruta 8.
- **Variocolores** de las generaciones 8 y 9 con su propio modelo (del mod Expansion).
- **Arreglos sobre el mod Expansion:** las habilidades con número 256 o más ya se asignan bien, y la crianza da la forma normal de Voltorb, Wooper y Flabébé.

### Requisitos

1. **Tu propio cartucho de Ultraluna, volcado por ti** con una 3DS y **GodMode9**. Tiene que ser la **versión 1.0** (Title ID `00040000001B5100`), sin la actualización. Aquí no hay enlaces a ROM ni los habrá.
2. **El mod USUM Expansion**, de su fuente oficial y en esta versión exacta:
   - El código del commit **`596e6b9a09ef74ded99452f1470a92cbc905d362`** del repositorio de TheSomewhatUnknownGuy. Zip de ese commit: <https://github.com/TheSomewhatUnknownGuy/PokemonUSUMExpansion/archive/596e6b9a09ef74ded99452f1470a92cbc905d362.zip>
   - El fichero de modelos **v1.42** (se llama `4` y va en `romfs/a/0/9/4`), del enlace de la ficha oficial en GameBanana: <https://gamebanana.com/wips/102511>. Mide **2.266.714.724 bytes**; SHA-256 `263902dd45e7e5d9bc9ccb469ff34144819043be0b4598439fc14bcf3c45bfa5`. Si el autor lo cambia, el kit lo detecta y no sigue.
3. **Python 3.8 o más nuevo**, en Windows.
4. **xdelta3 3.2.2**, de su release oficial en GitHub: <https://github.com/jmacd/xdelta/releases/tag/v3.2.2> (fichero `xdelta3-3.2.2-windows-x86_64.zip`). No va en el kit: bájalo tú y pon `xdelta3.exe` en la carpeta del kit, al lado de `aplicar.bat`.
5. Para jugar: **Azahar** (probado con la 2126.2) o una **3DS con Luma3DS** (sin probar todavía).
6. Unos **5 GB libres** en el disco: el resultado ocupa 2,3 GB, casi todo por los modelos del mod.

### Instalación

1. **Baja el kit.** Lo más cómodo es el zip `LunaInfinita-0.2.zip` de la página de *Releases* de este repositorio: descomprímelo en una carpeta. También vale la carpeta `kit/` de este repositorio, que trae lo mismo que el zip. Esa carpeta es «la carpeta del kit» de los pasos siguientes.
2. Baja xdelta3 3.2.2 (arriba), descomprímelo y copia `xdelta3.exe` en la carpeta del kit, al lado de `aplicar.bat`.
3. Saca el **romfs** de tu volcado (la carpeta con `a\` y los `.cro` dentro). **Con Azahar** (probado con la 2126.2): clic derecho sobre el juego en la lista de juegos y «Volcar RomFS» («Dump RomFS» con Azahar en inglés). Tarda de unos segundos a algún minuto y, al terminar, Azahar abre la carpeta `dump\romfs\00040000001B5100` de su carpeta de usuario: **esa es la carpeta `romfs`** que le das al kit (en la línea de órdenes, `--volcado`). Saca el juego original aunque tengas mods puestos en Azahar. Probado con el juego como fichero (`.cxi`) en una carpeta de la lista y con el juego instalado dentro de Azahar (la entrada de «Títulos Instalados»); si Azahar no lo vuelca, usa GodMode9. Con GodMode9 o tus herramientas de 3DS de siempre también vale. Si el romfs no es el de la 1.0 original, el kit lo detecta.
4. Descomprime el zip del mod Expansion. El fichero de modelos `4` puede quedarse donde quieras.
5. Haz doble clic en `aplicar.bat` y contesta: la carpeta `romfs`, la carpeta del mod, el fichero `4` (si no está dentro del mod) y una **carpeta nueva y vacía** para el resultado. Puedes arrastrar cada carpeta a la ventana.
6. El kit comprueba la huella (SHA-256) de cada fichero de tu juego y de tu mod **antes de escribir nada**, monta el hack en la carpeta nueva (unos 2 minutos) y vuelve a comprobar cada fichero al final. Nunca cambia tus ficheros.
7. **Azahar:** clic derecho sobre Ultraluna, «Open», «Mods Location». Deja esa carpeta vacía (guarda antes lo que tuviera) y copia dentro **todo lo que hay en** la carpeta `00040000001B5100` del resultado.
8. **Haz copia de tu partida** antes de jugar. Una partida del hack puede no servir sin el hack.

Detalle, línea de órdenes y qué hacer si algo falla: `kit/INSTRUCCIONES.md` (en el zip, `INSTRUCCIONES.md`).

### Problemas conocidos

- **Fuera, porque cuelgan el juego:** Regieleki, Ogerpon con máscara y Calyrex jinete espectral.
- **Bosque de Poni:** mientras está pendiente la misión del Stakataka, el Stakataka de la historia sale en casi todos los combates de esa zona, y al huir el juego te lleva a casa. Furioseta, que sale ahí, es muy difícil de encontrar hasta que termines esa misión.
- **Sin probar en una 3DS real.** Todo está probado en Azahar. Si quieres ser la primera prueba en consola, sigue la guía `prueba-consola-3ds.md` (borrador, en español).
- **Textos de la Pokédex propios, no los oficiales.** Las categorías y descripciones de las especies 808 en adelante, y las descripciones de las especies 1 a 807 que no son de Alola (el juego original las trae vacías), son textos nuestros en los 10 idiomas del juego. Los nombres, la altura y el peso son los de siempre, y lo que ya traía el juego (las especies de Alola y algunas descripciones en alemán) no se toca.
- **Pokédex recortada:** las especies 808 en adelante no salen al filtrar en el buscador, tienen una sola forma en la Pokédex (sin hembra ni variocolor propios en la ficha) y no enseñan la ficha al capturarlas. Los contadores de la Pokédex siguen siendo los de Alola.
- Castform y la línea de Goomy solo salen como aliado SOS con lluvia, como en Ultraluna.
- Solo vale con la **versión 1.0** del juego y con el **commit y los modelos exactos** del mod de arriba.

### Créditos

- **Pokémon USUM Expansion**, de **TheSomewhatUnknownGuy**: <https://github.com/TheSomewhatUnknownGuy/PokemonUSUMExpansion> y su ficha de GameBanana, <https://gamebanana.com/wips/102511> (publicada por Aqua_). Este hack es imposible sin su trabajo. Su ficha de GameBanana usa la licencia CC BY-NC-SA 4.0 (<https://creativecommons.org/licenses/by-nc-sa/4.0/>) y su repositorio, en el commit `596e6b9`, incluye un fichero `LICENSE` CC0 1.0. Los parches de este hack modifican ficheros de ese mod, y por eso nuestra parte va con la CC BY-NC-SA 4.0. El kit no reparte ningún fichero suyo: cada jugador se baja el mod de su fuente oficial.
- **pk3DS**, de kwsch, y sus forks para Ultrasol y Ultraluna (adhfult y TheSomewhatUnknownGuy).
- **USUM-Studio**, de Aqua-0 (licencia GPL-3.0). La compresión LZ11, la escritura de GARC y los contenedores de `kit/recetas.py` reproducen su código (`formats/compression.cpp`, `formats/archive.cpp` y `formats/container.cpp`).
- **PKHeX** (el fork de Aqua-0 que enlaza el mod Expansion) y **PKHeX-USUM-Hack**, de ABZB: forks del PKHeX de kwsch.
- **PokeAPI**: datos de especies y nombres. Las descripciones y categorías de la Pokédex que añade el hack ya no salen de ahí: son textos propios.
- **xdelta3**, de Joshua MacDonald (jmacd).
- **Azahar**, el emulador con el que se ha probado todo.
- **Coautor del diseño:** nelidian.
- Hecho por **ZeroitMods**.

### Permiso del autor del Expansion

El 18-11-2026 pedimos permiso al autor del mod Expansion por mensaje privado en GameBanana y en una Discussion de su repositorio de GitHub (<https://github.com/TheSomewhatUnknownGuy/PokemonUSUMExpansion/discussions/17>). No hubo respuesta, así que Luna Infinita se publica cumpliendo la licencia de su ficha de GameBanana (CC BY-NC-SA 4.0): crédito completo, sin uso comercial y con la misma licencia. Si el autor pide que se retire o que se cambie algo, se hará.

### Licencia / License

- **Código del kit** (`kit/parches.py`, `kit/recetas.py` y `kit/aplicar.bat`): licencia **GPL-3.0** (solo la versión 3), en `LICENSE`. Va con la GPL porque `kit/recetas.py` adapta código de **USUM-Studio**, de Aqua-0 (<https://github.com/Aqua-0/USUM-Studio>), que tiene esa licencia.
- **Nuestra parte de los parches y nuestros textos**: **CC BY-NC-SA 4.0** (<https://creativecommons.org/licenses/by-nc-sa/4.0/>), en `LICENSE-contenido.md`: la misma licencia que la ficha del mod Expansion en GameBanana.
- El código puedes usarlo, cambiarlo y repartirlo según la GPL-3.0: lo que repartas tiene que seguir con la GPL-3.0 e ir con su código fuente. Los parches y los textos, dando crédito a ZeroitMods, sin uso comercial y, si los cambias, con la misma licencia. El código del kit, también la parte adaptada de USUM-Studio, va entero con la GPL-3.0. Por lo demás, las licencias cubren solo nuestra aportación: todo lo del juego original es de sus dueños (ver el aviso legal), y el mod Expansion conserva su propia licencia.
- *English:* the kit's code is under the **GPL-3.0** license (version 3 only, `LICENSE`), because `kit/recetas.py` adapts code from **USUM-Studio** by Aqua-0, which uses that license; our part of the patches and our texts are under **CC BY-NC-SA 4.0** (`LICENSE-contenido.md`), the same license as the Expansion mod's GameBanana page. You can use, change and share the code under GPL-3.0 (what you share stays under GPL-3.0 and comes with its source code); the patches and texts with credit to ZeroitMods, non-commercially and, if you change them, under the same license. The licenses only cover our contribution: everything from the original game belongs to its owners (see the legal notice), and the Expansion mod keeps its own license.

### Aviso legal

Pokémon es una marca registrada de Nintendo, Game Freak y The Pokémon Company. Este es un proyecto de fans, gratuito y sin ánimo de lucro, sin relación con ellos. No se reparte ninguna ROM ni ningún fichero del juego: hace falta tu propio cartucho original.

---

## English

**Infinite Moon** (Luna Infinita) is a fan-made hack of **Pokémon Ultra Moon** (3DS) by **ZeroitMods**. It builds on the **USUM Expansion** mod and adds catchable species from generations 1 to 9 across Alola, a Pokédex up to No. 1025 and a **post-game second round** of much harder rematches.

This repository holds **only the patch kit**: there is no ROM here, no game files, and no models or files from the Expansion mod. You provide your own game dump and your own copy of the mod, and the kit builds the hack on your PC. It is free and will stay free.

> **AI notice:** this hack was made with the help of generative AI (tool code, event scripts, texts and translations).

### Features

- **Generations 1 to 9, catchable across Alola.** New species in the grass, water and SOS calls of all four islands. More show up after the League: the 20 Paradox species, starters from other regions, Gible, Vanillite and the Alola starters.
- **Pokédex up to No. 1025, with habitat.** The list goes up to Pecharunt, and the habitat map shows where each species appears with the new distribution. The categories and entries the hack adds are **our own texts** in all 10 game languages, not the official ones.
- **Legendaries, Mythicals and Ultra Beasts in one-off battles.** After the League, **19 characters** around Alola offer **58 one-off battles** (with a menu when they have more than one), at level 60. For example, Arceus at the Altar of the Moone, or the legendaries of each Ultra Wormhole. If you run or knock it out, it comes back until you catch it.
- **A second round of the League in three difficulties.** A new character in the Hau'oli City center lets you pick (and change it any time):
  - **Normal:** the game's usual rematches.
  - **Hard** and **Extreme:** new teams from level 60 to 100, with Mega Evolution and Z-Moves, and the highest AI.
  - **Rematches with the captains and kahunas**, each one with a new character next to the original, and the **Elite Four and Hau** (title defense) on Hard and Extreme, in order.
  - **Rewards:** Gold Bottle Caps, Mega Stones and eggs with 3 perfect IVs (with Hidden Ability on Extreme) the first time, and a small reward on every rematch.
- **Regional forms and variants.** The regional forms from the mod, plus Alcremie flavours, Squawkabilly plumages, Tatsugiri forms, authentic Sinistea and Poltchageist, Roaming Gimmighoul, female Indeedee and Bloodmoon Ursaluna in the wild. Dada Zarude, Ice Rider Calyrex and Therian Enamorus in one-off battles.
- **Level-up evolutions.** Evolutions that need trading, items or methods that don't exist in generation 7 now happen by level, so you can play alone (for example, Onix evolves into Steelix at 45, Kingambit at 60 and Porygon-Z at 53). Regional forms evolve into a form that exists.
- **Fossils.** The Konikoni City fossil shop sells all 10 Ultra Sun and Ultra Moon fossils, and the Galar fossils are a gift at the Route 8 lab.
- **Shiny forms** from generations 8 and 9 with their own model (from the Expansion mod).
- **Fixes on top of the Expansion mod:** abilities numbered 256 and above are now assigned correctly, and breeding gives the regular form of Voltorb, Wooper and Flabébé.

### Requirements

1. **Your own Ultra Moon cartridge, dumped by you** with a 3DS and **GodMode9**. It has to be **version 1.0** (Title ID `00040000001B5100`), without the update. There are no ROM links here and there never will be.
2. **The USUM Expansion mod**, from its official source, in this exact version:
   - The code at commit **`596e6b9a09ef74ded99452f1470a92cbc905d362`** of TheSomewhatUnknownGuy's repository. Zip of that commit: <https://github.com/TheSomewhatUnknownGuy/PokemonUSUMExpansion/archive/596e6b9a09ef74ded99452f1470a92cbc905d362.zip>
   - The **v1.42** model file (named `4`, it goes in `romfs/a/0/9/4`), from the link on the official GameBanana page: <https://gamebanana.com/wips/102511>. It is **2,266,714,724 bytes**; SHA-256 `263902dd45e7e5d9bc9ccb469ff34144819043be0b4598439fc14bcf3c45bfa5`. If the author changes it, the kit detects it and stops.
3. **Python 3.8 or newer**, on Windows.
4. **xdelta3 3.2.2**, from its official GitHub release: <https://github.com/jmacd/xdelta/releases/tag/v3.2.2> (file `xdelta3-3.2.2-windows-x86_64.zip`). It is not in the kit: download it and put `xdelta3.exe` in the kit folder, next to `aplicar.bat`.
5. To play: **Azahar** (tested with 2126.2) or a **3DS with Luma3DS** (not tested yet).
6. About **5 GB of free space**: the result takes 2.3 GB, almost all of it the mod's models.

### Installation

1. **Get the kit.** The easy way is the `LunaInfinita-0.2.zip` file from this repository's *Releases* page: unzip it into a folder. The `kit/` folder of this repository works too, with the same contents as the zip. That folder is "the kit folder" in the next steps.
2. Download xdelta3 3.2.2 (above), unzip it and copy `xdelta3.exe` into the kit folder, next to `aplicar.bat`.
3. Extract the **romfs** from your dump (the folder with `a\` and the `.cro` files inside). **In Azahar** (tested with 2126.2): right-click the game in the game list and choose "Dump RomFS" ("Volcar RomFS" with Azahar in Spanish). It takes from a few seconds to a minute or so and, when it finishes, Azahar opens the `dump\romfs\00040000001B5100` folder inside its user folder: **that is the `romfs` folder** you give the kit (`--volcado` on the command line). It dumps the original game even if you have mods installed in Azahar. Tested with the game as a file (`.cxi`) in a game list folder and with the game installed inside Azahar (its entry in the game list); if Azahar won't dump it, use GodMode9. GodMode9 or your usual 3DS tools work too. If the romfs isn't the original 1.0, the kit detects it.
4. Unzip the Expansion mod. The `4` model file can stay wherever you like.
5. Double-click `aplicar.bat` and answer: the `romfs` folder, the mod folder, the `4` file (if it isn't inside the mod) and a **new, empty folder** for the result. You can drag each folder into the window. (The tool asks in Spanish; it asks for those four things in that order.)
6. The kit checks the fingerprint (SHA-256) of every file of your game and your mod **before writing anything**, builds the hack in the new folder (about 2 minutes) and checks every file again at the end. It never changes your files.
7. **Azahar:** right-click Ultra Moon, "Open", "Mods Location". Empty that folder (back up what was there first) and copy **everything inside** the result's `00040000001B5100` folder into it.
8. **Back up your save** before playing. A save from the hack may not work without the hack.

Command line and troubleshooting (in Spanish): `kit/INSTRUCCIONES.md` (`INSTRUCCIONES.md` in the zip). Command line, from the kit folder:

```
python parches.py aplicar --volcado "D:\UltraMoon\romfs" --mod "D:\Expansion" --modelos "D:\Expansion\4" --salida "C:\Infinite Moon"
```

### Known issues

- **Left out, because they freeze the game:** Regieleki, masked Ogerpon and Shadow Rider Calyrex.
- **Poni Grove:** while the Stakataka mission is pending, the story's Stakataka shows up in almost every battle in that area, and running away sends you home. Brute Bonnet, which lives there, is very hard to find until you finish that mission.
- **Not tested on real 3DS hardware.** Everything was tested in Azahar. If you want to be the first console test, follow the `prueba-consola-3ds.md` guide (a draft, in Spanish).
- **Our own Pokédex texts, not the official ones.** The categories and entries for species 808 and above, and the entries for species 1 to 807 that aren't from Alola (empty in the original game), are our own texts in all 10 game languages. Names, height and weight are the usual ones, and what the game already had (the Alola species and a few German entries) is left untouched.
- **Trimmed Pokédex:** species 808 and above don't show up in the search filters, have a single form in the Pokédex (no female or shiny entry of their own) and don't show their entry when caught. The Pokédex counters are still the Alola ones.
- Castform and the Goomy line only appear as SOS allies in the rain, as in Ultra Moon.
- Only works with game **version 1.0** and the mod's **exact commit and models** listed above.

### Credits

- **Pokémon USUM Expansion**, by **TheSomewhatUnknownGuy**: <https://github.com/TheSomewhatUnknownGuy/PokemonUSUMExpansion> and its GameBanana page, <https://gamebanana.com/wips/102511> (posted by Aqua_). This hack would be impossible without it. Its GameBanana page uses the CC BY-NC-SA 4.0 license (<https://creativecommons.org/licenses/by-nc-sa/4.0/>) and its repository, at commit `596e6b9`, includes a CC0 1.0 `LICENSE` file. This hack's patches modify files from that mod, so our part uses CC BY-NC-SA 4.0. The kit ships none of its files: every player downloads the mod from its official source.
- **pk3DS**, by kwsch, and its Ultra Sun and Ultra Moon forks (adhfult and TheSomewhatUnknownGuy).
- **USUM-Studio**, by Aqua-0 (GPL-3.0 license). The LZ11 compression, GARC writing and containers in `kit/recetas.py` reproduce its code (`formats/compression.cpp`, `formats/archive.cpp` and `formats/container.cpp`).
- **PKHeX** (the Aqua-0 fork linked by the Expansion mod) and **PKHeX-USUM-Hack**, by ABZB: forks of kwsch's PKHeX.
- **PokeAPI**: species data and names. The Pokédex entries and categories the hack adds no longer come from there: they are our own texts.
- **xdelta3**, by Joshua MacDonald (jmacd).
- **Azahar**, the emulator everything was tested on.
- **Design co-author:** nelidian.
- Made by **ZeroitMods**.

### Permission from the Expansion's author

On 18 November 2026 we asked the Expansion mod's author for permission, by private message on GameBanana and in a Discussion on their GitHub repository (<https://github.com/TheSomewhatUnknownGuy/PokemonUSUMExpansion/discussions/17>). There was no answer, so Infinite Moon is published following the license of their GameBanana page (CC BY-NC-SA 4.0): full credit, no commercial use and the same license. If the author asks for it to be taken down or for anything to be changed, it will be.

### License / Licencia

- **Kit code** (`kit/parches.py`, `kit/recetas.py` and `kit/aplicar.bat`): **GPL-3.0** license (version 3 only), in `LICENSE`. It is GPL because `kit/recetas.py` adapts code from **USUM-Studio** by Aqua-0 (<https://github.com/Aqua-0/USUM-Studio>), which uses that license.
- **Our part of the patches and our texts**: **CC BY-NC-SA 4.0** (<https://creativecommons.org/licenses/by-nc-sa/4.0/>), in `LICENSE-contenido.md`: the same license as the Expansion mod's GameBanana page.
- You can use, change and share the code under GPL-3.0: what you share has to stay under GPL-3.0 and come with its source code. The patches and texts: with credit to ZeroitMods, non-commercially and, if you change them, under the same license. The kit's code, including the part adapted from USUM-Studio, is all under GPL-3.0. Otherwise, the licenses only cover our own contribution: everything from the original game belongs to its owners (see the legal notice), and the Expansion mod keeps its own license.
- *Español:* el código del kit va con licencia **GPL-3.0** (solo la versión 3, `LICENSE`), porque `kit/recetas.py` adapta código de **USUM-Studio**, de Aqua-0, que tiene esa licencia; nuestra parte de los parches y nuestros textos, con **CC BY-NC-SA 4.0** (`LICENSE-contenido.md`), la misma licencia que la ficha del mod Expansion en GameBanana. El código puedes usarlo, cambiarlo y repartirlo según la GPL-3.0 (lo que repartas sigue con la GPL-3.0 y va con su código fuente); los parches y los textos, dando crédito a ZeroitMods, sin uso comercial y, si los cambias, con la misma licencia. Las licencias cubren solo nuestra aportación: todo lo del juego original es de sus dueños (ver el aviso legal), y el mod Expansion conserva su propia licencia.

### Legal notice

Pokémon is a trademark of Nintendo, Game Freak and The Pokémon Company. This is a free, non-profit fan project with no connection to them. No ROM or game file is distributed: you need your own original cartridge.
