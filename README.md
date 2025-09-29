### Install / Update packaging tools (In global condition)

python -m pip install -U "pyinstaller>=6,<7"

# Simplest: Folder mode(stable)

pyinstaller qrcode_generator_final.py

# App operate on .\dist\your_app\; execute .\dist\your_app\your_app.exe

### Easier to take out

pyinstaller --onefile your_app.py

# App in .\dist\your_app.exe

### If you have source file:

pyinstaller --onefile --add-data "assets;assets" your_app.py

### GUI Application (No black windows):

pyinstaller --onefile --windowed your_app.py
