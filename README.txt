Guerilla Prism Plugin
=====================

This package installs a Prism 2 app plugin for Guerilla Render 2.4.x.

Tested setup
------------

- Guerilla Render 2.4.29
- Prism 2 installed in C:\Program Files\Prism2
- Python 3.9 x64 used by Guerilla
- PySide2 installed in the Python 3.9 environment

What is included
----------------

- Prism app plugin: PrismPlugin\Guerilla
- Guerilla startup bootstrap: GuerillaBootstrap\PrismInit.py
- Guerilla plugin loader: GuerillaBootstrap\prism_guerilla.py
- A PowerShell installer: install.ps1

The plugin adds these entries to the Guerilla "Prism" menu:

- Prism Save Version
- Prism Project Browser
- Prism State Manager
- Prism Settings

It also includes the custom Guerilla-colored Prism UI styling, frame range sync for shot scenes, silent Save Version behavior, and thumbnail fallback support.

Prerequisites
-------------

1. Install Prism 2.
2. Install Guerilla Render 2.4.x.
3. Configure Guerilla to use Python 3.9 x64.
4. Install PySide2 in that Python:

   C:\Path\To\Python39\python.exe -m pip install PySide2

5. Make sure Guerilla starts correctly with Python 3 before installing this plugin.

For Guerilla Python 3, these environment variables are typically needed:

GUERILLA_PYTHON3=1
GUERILLA_PYTHON3_LIBRARY=C:\Path\To\Python39\python39.dll

Automatic installation
----------------------

1. Close Guerilla Render and Prism.
2. Extract this zip.
3. Open PowerShell as Administrator in the extracted folder.
4. Run:

   powershell -ExecutionPolicy Bypass -File .\install.ps1

Default install paths used by the script:

- Prism: C:\Program Files\Prism2
- Guerilla: C:\Program Files\Guerilla Render
- Prism plugin folder: %USERPROFILE%\Documents\Prism2\plugins

If your paths are different, run:

   powershell -ExecutionPolicy Bypass -File .\install.ps1 -PrismRoot "D:\Apps\Prism2" -GuerillaRoot "D:\Apps\Guerilla Render" -PrismPluginRoot "$env:USERPROFILE\Documents\Prism2\plugins"

The installer creates a backup here before replacing files:

%USERPROFILE%\Documents\Prism2\backups

Manual installation
-------------------

If you do not want to use the PowerShell installer, copy the files manually:

1. Copy this folder:

   PrismPlugin\Guerilla

   to:

   %USERPROFILE%\Documents\Prism2\plugins\Guerilla

2. Copy:

   GuerillaBootstrap\PrismInit.py

   to:

   C:\Program Files\Guerilla Render\python\PrismInit.py

3. Copy:

   GuerillaBootstrap\prism_guerilla.py

   to:

   C:\Program Files\Guerilla Render\plugins\prism_guerilla.py

4. If you installed Prism, Guerilla, or the plugin in custom locations, set these user environment variables:

   PRISM_ROOT=C:\Path\To\Prism2
   PRISM_GUERILLA_PLUGIN=C:\Path\To\Documents\Prism2\plugins\Guerilla
   GUERILLA_ROOT=C:\Path\To\Guerilla Render

5. Restart Guerilla Render.

Quick test
----------

1. Start Guerilla Render.
2. Open the "Prism" menu.
3. Launch "Prism Project Browser" or "Prism State Manager".
4. Open a Prism scene and try "Prism Save Version".

Troubleshooting
---------------

If the Prism menu does not appear:

- Check that C:\Program Files\Guerilla Render\plugins\prism_guerilla.py exists.
- Check that C:\Program Files\Guerilla Render\python\PrismInit.py exists.
- Confirm that Guerilla is running with Python 3.9, not Python 2.6.

If Prism windows do not open:

- Confirm Prism is installed and PRISM_ROOT points to the correct Prism folder.
- Confirm PySide2 is installed in the Python used by Guerilla.
- Restart Windows after changing user or system environment variables.

If Save Version fails:

- Open the scene from a valid Prism project path first.
- Make sure the Prism project is valid and accessible.
- Check the Guerilla console output for Prism messages.
