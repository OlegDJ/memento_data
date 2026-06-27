import sys
from PyInstaller.utils.hooks import collect_all

tkextrafont_datas, tkextrafont_binaries, tkextrafont_hiddenimports = collect_all('tkextrafont')

a = Analysis(
    ['program.py'],
    binaries=[*tkextrafont_binaries],
    datas=[*tkextrafont_datas],
    hiddenimports=[*tkextrafont_hiddenimports],
)

pyz = PYZ(a.pure)

exe = EXE(
    pyz,
    a.scripts,
    a.binaries,
    a.datas,
    name='Memento Data',
    console=False,
    icon='resources/app_icon.ico' if sys.platform == 'win32' else None,
)