#!/bin/zsh
# Build P2PP.app with py2app and wrap it in a drag-to-Applications DMG: dist/P2PP_<version>.dmg
set -e
cd "$(dirname "$0")"

[ -x .venv/bin/python ] || python3 -m venv .venv
.venv/bin/pip install -q PyQt5 PyQtWebEngine requests requests-toolbelt py2app

version=$(.venv/bin/python version.py)
rm -rf build dist
.venv/bin/python setup.py py2app

mkdir -p dist/dmg
mv dist/P2PP.app dist/dmg/
codesign --force --deep -s - dist/dmg/P2PP.app  # ad-hoc signature, required to run on Apple Silicon
ln -s /Applications dist/dmg/Applications
hdiutil create -volname "P2PP $version" -srcfolder dist/dmg -fs HFS+ -format UDZO -ov "dist/P2PP_${version}.dmg"
echo "Built dist/P2PP_${version}.dmg"
