# -*- mode: python ; coding: utf-8 -*-
"""Spécification PyInstaller portable pour ANA-STAT.abt.

À lancer depuis la racine du dépôt :
    .venv\\Scripts\\pyinstaller.exe "Donnée complet du projet\\ANA-STAT.abt.spec" --noconfirm --clean
"""

from pathlib import Path

from PyInstaller.utils.hooks import collect_all, collect_submodules

PROJET = Path(SPECPATH).resolve()

datas = [
    (str(PROJET / "SIG" / "donnees_cartes"), "SIG/donnees_cartes"),
    (str(PROJET / "Assets"), "Assets"),
]
binaries = []
hiddenimports = ["docx"]
hiddenimports += collect_submodules("numpy")
hiddenimports += collect_submodules("scipy")
hiddenimports += collect_submodules("sklearn")
hiddenimports += collect_submodules("statsmodels")

for paquet in ("PyQt6", "matplotlib", "pandas"):
    donnees_paquet, binaires_paquet, imports_paquet = collect_all(paquet)
    datas += donnees_paquet
    binaries += binaires_paquet
    hiddenimports += imports_paquet

a = Analysis(
    [str(PROJET / "main.py")],
    pathex=[],
    binaries=binaries,
    datas=datas,
    hiddenimports=hiddenimports,
    hookspath=[],
    hooksconfig={},
    runtime_hooks=[],
    excludes=[
        "matplotlib.tests", "numpy.tests", "scipy.tests", "sklearn.tests",
        "pandas.tests", "statsmodels.tests", "pytest", "torch",
    ],
    noarchive=False,
    optimize=0,
)
pyz = PYZ(a.pure)

exe = EXE(
    pyz,
    a.scripts,
    [],
    exclude_binaries=True,
    name="ANA-STAT.abt",
    debug=False,
    bootloader_ignore_signals=False,
    strip=False,
    upx=True,
    console=False,
    disable_windowed_traceback=False,
    argv_emulation=False,
    target_arch=None,
    codesign_identity=None,
    entitlements_file=None,
)
coll = COLLECT(
    exe,
    a.binaries,
    a.datas,
    strip=False,
    upx=True,
    upx_exclude=[],
    name="ANA-STAT.abt",
)
