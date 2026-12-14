@echo off
rem aplicar.bat - Monta el hack de Ultraluna con TU volcado y TU mod Expansion (doble clic).
rem Pide por teclado las carpetas que falten. No toca tus ficheros: deja el resultado en una carpeta nueva.
rem Necesita Python 3 y xdelta3.exe 3.2.2 al lado de este fichero (ver INSTRUCCIONES.md).
rem Licencia: GPL-3.0-only. Copyright (C) 2026 ZeroitMods. SPDX-License-Identifier: GPL-3.0-only
rem Texto completo en el fichero LICENSE del kit. Se reparte SIN NINGUNA GARANTÍA.
rem aplicar.bat - Builds the Ultraluna hack with YOUR dump and YOUR Expansion mod (double-click).
rem Asks on the keyboard for any missing folders. It does not touch your files: it leaves the result in a new folder.
rem Requires Python 3 and xdelta3.exe 3.2.2 next to this file (see INSTRUCCIONES.md).
rem License: GPL-3.0-only. Copyright (C) 2026 ZeroitMods. SPDX-License-Identifier: GPL-3.0-only
rem Full text in the kit's LICENSE file. Distributed WITHOUT ANY WARRANTY.

chcp 65001 >nul
cd /d "%~dp0"

rem Usa el lanzador «py» si está; si no, «python»
rem Use the «py» launcher if available; otherwise, «python»
where py >nul 2>nul
if %errorlevel%==0 (set "PYTHON=py -3") else (set "PYTHON=python")

%PYTHON% "%~dp0parches.py" aplicar --kit "%~dp0." %*
echo.
pause
