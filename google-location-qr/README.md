# Google location QR code

Create a PNG QR code that opens a location in Google Maps when scanned.
Requires Python 3.9 or newer.

## Run

On this computer, double-click `run_qr.cmd`, or run it from PowerShell:

```powershell
.\run_qr.cmd
```

This launcher uses the Python runtime bundled with Codex and the dependencies
already installed in this folder. It does not require `python` on your PATH.
Images made with the launcher are saved in this folder. You can also provide arguments:

```powershell
.\run_qr.cmd "Accra, Ghana" -o accra.png
```

### Using a separate Python installation

Open a terminal in this folder, then run:

```powershell
python -m pip install -r requirements.txt
python generate_qr.py
```

Paste a Google Maps share link when prompted. To obtain it, open the place
in Google Maps, select **Share**, then **Copy link**.
The image is saved as `location_qr.png` in your current folder.

You can also pass the location and output filename directly:

```powershell
python generate_qr.py "https://www.google.com/maps/search/?api=1&query=Accra%2C%20Ghana" -o accra.png
python generate_qr.py "Accra, Ghana" -o accra_address.png
```

A place name or address creates a Maps search link; use the exact place's share
link for a specific destination. An existing image is preserved unless you add
`--overwrite`. Keep the white border when printing, and scan the finished image
to check the destination before sharing it.

QR generation happens locally. Internet access is needed to install the dependency
and to open Google Maps when scanning, but not to generate the image.
