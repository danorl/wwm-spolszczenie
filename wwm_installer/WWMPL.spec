from pathlib import Path

root = Path(SPECPATH)
analysis = Analysis([str(root / "main.py")])
# The launcher uses QWidget and QPainter, with no OpenGL rendering.
analysis.binaries = [
    entry for entry in analysis.binaries
    if Path(entry[0]).name.lower() != "opengl32sw.dll"
]
modules = PYZ(analysis.pure)
exe = EXE(
    modules,
    analysis.scripts,
    analysis.binaries,
    analysis.datas,
    [],
    name="WWMPL-Arima-2.3.2",
    console=False,
    upx=False,
    icon=str(root / "assets" / "ikona.ico"),
)
