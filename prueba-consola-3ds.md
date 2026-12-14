# Probar Luna Infinita en una 3DS real (borrador)

> **Borrador del 17-11-2026, sin probar todavía en consola.** Todo lo de Luna Infinita está probado en Azahar 2126.2; esta guía es para quien tenga una 3DS con Luma3DS y quiera ser la primera prueba en consola. Al final hay una lista corta de qué mirar y dónde están los riesgos que vemos.

## 1. Qué hace falta

- Una **3DS, 2DS, New 3DS o New 2DS con Luma3DS**. La última versión publicada es la **v13.5** (página de versiones de LumaTeam en GitHub, consultada el 17-11-2026; la página dice «2 de noviembre» sin año).
- **Ultraluna versión 1.0**, en cartucho o instalado: Title ID `00040000001B5100`. **La actualización 1.2 no puede estar instalada en la consola.** Si lo está, desinstálala desde la gestión de datos de la *Configuración de la consola* (o con FBI): borra solo la actualización (Title ID `0004000E001B5100`), no el juego. Ver el riesgo 4 del apartado 5.
- La **carpeta montada** que da el kit con `parches.py aplicar`: `salida\00040000001B5100\`, con `exefs\`, `romfs\`, `SpritesCredits\` y `README.txt`. Es la misma carpeta que se usa en Azahar.
- Una **tarjeta SD con unos 3 GB libres**: el `romfs` montado ocupa 2,7 GB. El fichero más grande, el de modelos (`romfs\a\0\9\4`), mide 2,27 GB. Cabe en FAT32, porque el tope de esa tarjeta es 4 GB por fichero.
- **Copia de tu partida antes de nada**, con Checkpoint o JKSM. Una partida con especies de las generaciones 8 y 9 no es para el juego original, ni para Pokémon Bank ni para HOME.

## 2. Dónde va cada fichero en la SD

Luma3DS carga los parches de juego desde `/luma/titles/<Title ID>/`. Lo dice la wiki oficial («Optional features», sección *Enable game patching*: `code.bin` en la carpeta del Title ID y los ficheros del romfs en `romfs`) y lo confirma su código (`sysmodules/loader/source/patcher.c`, rama master: rutas `/luma/titles/0000000000000000/code.bin` y `/luma/titles/0000000000000000/romfs`, con el Title ID escrito encima). Las dos fuentes se consultaron el 17-11-2026. El comentario del código dice que el Title ID va «in hex, uppercase». El README del mod Expansion pide lo mismo para la consola.

Queda así:

```
SD:\
└── luma\
    └── titles\
        └── 00040000001B5100\        <- Ultraluna (en mayúsculas)
            ├── code.bin             <- copiado de exefs\code.bin (SIN la carpeta exefs)
            └── romfs\               <- la carpeta romfs entera (Battle.cro, Zukan.cro, a\...)
```

- **`code.bin` va suelto en la carpeta del Title ID,** no dentro de `exefs\`. En Azahar va en `exefs\code.bin`; en la consola, no.
- **No hace falta `exheader.bin`.** El hack no cambia la cabecera extendida (ver el apartado 5).
- `README.txt` y `SpritesCredits\` no hacen falta en la SD.
- Si había otro mod de Ultraluna en esa carpeta, **muévelo fuera antes**. Mezclar ficheros de dos mods rompe el juego.

**Antes de copiar a la SD,** comprueba la carpeta montada con el kit, desde la carpeta del kit y con `xdelta3.exe` a su lado, como para `aplicar`:

```
python parches.py comprobar --carpeta "<ruta>\salida\00040000001B5100"
```

Tiene que acabar en «Carpeta: 57 de 57 ficheros iguales byte a byte al resultado del kit» y «Comprobación correcta». Se probó así el 17-11-2026 contra el mod montado en Azahar.

**Después de copiar,** mira que el `code.bin` de la SD sea el bueno. En PowerShell, con la SD en `F:`:

```powershell
Get-FileHash F:\luma\titles\00040000001B5100\code.bin    # debe dar EFF313BEBC9EDD50B9A7753D7E17259AFE7043418A49AACDBEEA8CEBC3ED217C
```

## 3. Activar la opción de Luma

1. Apaga la consola.
2. Mantén **SELECT** pulsado y enciéndela: sale el menú de configuración de Luma3DS.
3. Marca **«Enable game patching»**.
4. Pulsa **START** para guardar y reiniciar.

Sin esa opción, Luma no carga ni el `code.bin` ni el `romfs` de `/luma/titles/` (wiki oficial, «Optional features»; en el código, `patchLayeredFs` solo se llama con `CONFIG(PATCHGAMES)`). Comprobado en `patcher.c` el 17-11-2026.

## 4. Qué comprobar (lista corta)

Apunta en cada punto **sí / no / se cuelga** y, si puedes, saca una captura (Luma: L + ABAJO + SELECT abre el menú Rosalina, y desde ahí «Take screenshot»).

1. **Arranque.** El juego llega a la pantalla de título y carga tu partida con «Continuar». Si se queda en negro o la consola se reinicia, para aquí y apunta en qué momento pasó.
2. **Pokédex más allá de la 807.**
   - Abre la Pokédex desde el menú (X) y entra en la lista.
   - Baja manteniendo ABAJO hasta pasar la 807 (Volcanion) y sigue hasta la 1000 o más.
   - Tienen que salir los números de 4 cifras («1025 Pecharunt») sin colgarse.
   - Abre la ficha de alguna que tengas vista. Las que no has visto salen como «?» y no abren ficha: si no tienes ninguna de las nuevas, haz antes la prueba 3 (la Tarountula o la Pawmi de la Ruta 1 quedan vistas tras el combate) o mira solo que la lista llegue al final y vuelva.

   **Esta es la prueba más importante para la consola** (ver los riesgos 1 y 3).
3. **Combate con una especie de la generación 9.**
   - En la hierba de la **Ruta 1** salen Tarountula (917, 5 %) y Pawmi (921, 4 %).
   - En la **Ruta 4**, Yamper (835) y Tadbulb (938), un 10 % cada una.
   - En la **Ruta 5**, Milcery (868), Tandemaus (924) y Fidough (926), un 10 % cada una.

   Combate, mira que salgan el modelo y el nombre, y captura una si puedes.
4. **Guardar y cargar.** Guarda (X, Guardar), apaga la consola del todo, enciéndela y carga. Tienes que aparecer donde guardaste y la especie capturada tiene que estar en el equipo o en la caja.
5. **Revancha de la Liga** (solo si tu partida es de Campeón). Vuelve a la Liga Pokémon y combate con un miembro del Alto Mando. En la segunda vuelta puedes elegir Difícil o Extrema y sale un aviso propio («¡Reto de la segunda vuelta! …»). Apunta si el combate empieza, si se gana o se pierde sin colgarse y si después se recibe el premio.
6. **Legendario de un personaje** (combate único; solo tras la Liga). Por ejemplo:
   - el personaje del pasillo entre setos y tumbas de la **Colina del Recuerdo** ofrece a **Pecharunt**;
   - el de las **Ruinas de la Vida** (Afueras de Akala) ofrece a **Ting-Lu**.

   Háblale, acepta, combate y huye o captura. Apunta si sale el modelo del Veterano, el combate y el fondo.

## 5. Riesgos que vemos (léelos antes de empezar)

1. **El `code.bin` usa un hueco del ejecutable (código nuevo en `0x5B9A3C`).**
   - **Qué es:** el código declarado en la cabecera extendida acaba en `0x5B99F8`. El hack mete 40 instrucciones (los «ganchos» de la Pokédex hasta la 1025) en el relleno que queda hasta el final de esa página de memoria (`0x5BA000`).
   - **Por qué debería ir bien:** el cargador de Luma reserva `total_size × 0x1000` bytes (páginas de código, de datos de solo lectura y de datos). Lee el `code.bin` entero en ese bloque y crea el proceso por páginas completas (`sysmodules/loader/source/loader.c` y `patcher.c`, rama master, consultados el 17-11-2026). Así, el relleno de la última página de código se carga como código ejecutable.
   - **Riesgo:** sin probar en consola. Si algo falla, lo normal es que el juego se cuelgue **al bajar por la lista de la Pokédex más allá de la 807** o al abrir una ficha de las nuevas. Es justo la prueba 2.
2. **La cabecera extendida (exheader) no cambia.** El mod no trae `exheader.bin`, y el `code.bin` del hack mide lo mismo que el original: 5.914.624 bytes, que son 0x5A4 páginas, igual que código, datos de solo lectura y datos juntos según la cabecera. Luma solo se niega si el `code.bin` es **más grande** que ese bloque: entonces se detiene a propósito con `svcBreak`. **No hay riesgo aquí** mientras se use el `code.bin` del kit.
3. **Los `.cro` cambiados y su firma.**
   - **Qué pasa:** `Zukan.cro`, `Battle.cro`, `Bag.cro` y otros van cambiados, y el `.crr` del juego no recoge sus hashes nuevos. Luma parchea **siempre** el módulo del sistema `ro` (`0004013000003702`) para no comprobar la firma del CRR ni los SHA-256 de los CRO. Ese parche no depende de ninguna opción: `patcher.c`, rama master, consultado el 17-11-2026.
   - **Duda:** los envoltorios de `Zukan.cro` que piden los números de 4 cifras están **fuera del segmento de código del CRO, aunque en su misma página**. En consola debería ejecutarse igual, pero no se ha probado. Se ejercita con los números de 1000 en adelante de la prueba 2.
4. **Con la actualización 1.2 instalada no funciona.** El hack parte del ejecutable y del romfs de la **1.0**. Con la 1.2 instalada, la consola arranca la versión actualizada y Luma pone encima nuestro `code.bin` de la 1.0. La cabecera de la 1.2 no casa con él, así que lo esperable es un cuelgue nada más arrancar; además, el resto del romfs sería el de la 1.2. ⚠️ Esto es deducción, no está comprobado en consola. **Desinstala la actualización antes de probar.**
5. **Tiempos de carga.** Luma lee del `romfs` de la SD más de 50 ficheros, entre ellos los 2,27 GB de modelos y los 483 MB de `a\0\8\3`. Puede que las cargas tarden más que en el emulador. Apunta si alguna pantalla tarda muchísimo; no es un cuelgue mientras acabe.
6. **Memoria.** La Pokédex de 1025 deja el montón del juego con muy poco margen: 4.652 bytes libres, medidos en Azahar. Ese montón lo reserva el propio juego, así que en consola debería ser el mismo (⚠️ sin comprobar, también si cambia algo en una New 3DS). Si se cuelga al recorrer la Pokédex con muchas especies vistas, apúntalo con el número en el que se quedó.

## 6. Qué mandar de vuelta

- La lista del apartado 4 con sí / no / se cuelga.
- Modelo de consola, versión de Luma3DS y si el juego es de cartucho o instalado.
- Capturas de lo raro.
- Si se cuelga, el momento exacto, y si Luma enseña una pantalla de error con «Exception», una foto de ella.

## Fuentes (consultadas el 17-11-2026)

- Wiki de Luma3DS, «Optional features»: <https://github.com/LumaTeam/Luma3DS/wiki/Optional-features>.
- Código del cargador de Luma3DS, rama master:
  - <https://github.com/LumaTeam/Luma3DS/blob/master/sysmodules/loader/source/patcher.c>: rutas de `/luma/titles`, LayeredFS con `CONFIG(PATCHGAMES)`, tope de tamaño del `code.bin` y parche del módulo `ro`;
  - <https://github.com/LumaTeam/Luma3DS/blob/master/sysmodules/loader/source/loader.c>: bloque de memoria por páginas.
- Versiones de Luma3DS: <https://github.com/LumaTeam/Luma3DS/releases>.
- README del mod Pokémon USUM Expansion (instalación en consola con `code.bin` junto a `romfs`).
- Datos del hack (hueco del `code.bin`, envoltorios de `Zukan.cro`, montón de la Pokédex): documentación del proyecto, 06-11-2026 y 11-11-2026.
