#!/bin/bash
# Downloads Leaflet + Leaflet-Geoman to app/static/vendor/ for offline use.
# Run once from the project root before deploying to the Raspberry Pi.

set -e

VENDOR_DIR="app/static/vendor"
mkdir -p "$VENDOR_DIR/images"

echo "Downloading Leaflet 1.9.4..."
curl -sL -o "$VENDOR_DIR/leaflet.css"  "https://unpkg.com/leaflet@1.9.4/dist/leaflet.css"
curl -sL -o "$VENDOR_DIR/leaflet.js"   "https://unpkg.com/leaflet@1.9.4/dist/leaflet.js"

echo "Downloading Leaflet marker images..."
for img in marker-icon.png marker-icon-2x.png marker-shadow.png layers.png layers-2x.png; do
    curl -sL -o "$VENDOR_DIR/images/$img" \
        "https://unpkg.com/leaflet@1.9.4/dist/images/$img"
done

echo "Downloading Leaflet-Geoman 2.14.2..."
curl -sL -o "$VENDOR_DIR/leaflet-geoman.css" \
    "https://unpkg.com/@geoman-io/leaflet-geoman-free@2.14.2/dist/leaflet-geoman.css"
curl -sL -o "$VENDOR_DIR/leaflet-geoman.min.js" \
    "https://unpkg.com/@geoman-io/leaflet-geoman-free@2.14.2/dist/leaflet-geoman.min.js"

echo ""
echo "Done. Vendor files in $VENDOR_DIR/"
ls -lh "$VENDOR_DIR/"
