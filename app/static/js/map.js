document.addEventListener('DOMContentLoaded', () => {
    initMap();
});

let map;
let featureLayers = {};
let allFeatures = [];

function initMap() {
    // Woodhaven Living Laboratory, Fort Worth TX
    const defaultCenter = [32.7728704162493, -97.23415843672882];

    // Marker images are in vendor/images/ alongside leaflet.js — set explicitly
    // so the path is correct regardless of how the CSS is served.
    L.Icon.Default.mergeOptions({
        iconUrl:       '/static/vendor/images/marker-icon.png',
        iconRetinaUrl: '/static/vendor/images/marker-icon-2x.png',
        shadowUrl:     '/static/vendor/images/marker-shadow.png',
    });

    map = L.map('garden-map').setView(defaultCenter, 18);

    // Offline tiles downloaded by scripts/download_tiles.py
    L.tileLayer('/static/tiles/{z}/{x}/{y}.png', {
        maxNativeZoom: 19,   // highest zoom level we have tiles for
        maxZoom: 22,         // allow zooming past 19 — Leaflet scales up the z19 tiles
        attribution: '© <a href="https://www.openstreetmap.org/copyright">OpenStreetMap</a> contributors'
    }).addTo(map);

    // Setup Geoman drawing tools
    map.pm.addControls({
        position: 'topleft',
        drawMarker: true,
        drawPolygon: true,
        drawLine: true,
        drawCircle: false,
        drawCircleMarker: false,
        drawRectangle: true,
        editMode: true,
        dragMode: true,
        cutPolygon: false,
        removalMode: true
    });

    // Listeners for Geoman events
    map.on('pm:create', e => {
        handleFeatureCreate(e);
    });

    // Fetch initial data
    loadFeatures();
    
    // Layer toggles
    document.querySelectorAll('#layer-toggles input').forEach(input => {
        input.addEventListener('change', renderLayers);
    });
}

function loadFeatures() {
    fetch('/api/map/features')
        .then(res => res.json())
        .then(data => {
            if(data.features && data.features.length) {
                allFeatures = data.features;
                
                // If there's features, center on them
                const group = L.geoJSON(allFeatures);
                map.fitBounds(group.getBounds());
            }
            renderLayers();
        })
        .catch(err => console.error("Error loading map features:", err));
}

function renderLayers() {
    // Clear existing layers
    Object.values(featureLayers).forEach(layer => map.removeLayer(layer));
    featureLayers = {};

    const activeTypes = Array.from(document.querySelectorAll('#layer-toggles input:checked')).map(i => i.value);

    const filteredFeatures = allFeatures.filter(f => activeTypes.includes(f.properties.layer_type));

    const geoJsonLayer = L.geoJSON(filteredFeatures, {
        style: feature => {
            const type = feature.properties.layer_type;
            if (type === 'Management Zone') return { color: '#4CAF50', weight: 2, fillOpacity: 0.3 };
            if (type === 'Boundary') return { color: '#E53935', weight: 3, fillOpacity: 0 };
            if (type === 'Trail') return { color: '#795548', weight: 4, dashArray: '5, 5' };
            if (type === 'Building') return { color: '#607D8B', weight: 2 };
            return { color: '#2196F3', weight: 2 };
        },
        onEachFeature: (feature, layer) => {
            layer.feature = feature;
            
            // Enable editing
            layer.on('pm:edit', handleFeatureEdit);
            layer.on('pm:dragend', handleFeatureEdit);

            // Bind popup
            let popupContent = `<b>${feature.properties.name || 'Unnamed Feature'}</b><br>
                                Type: ${feature.properties.layer_type}`;
                                
            if(feature.properties.is_map_feature) {
                 popupContent += `<br><button class="btn btn-sm btn-danger-sm mt-2" onclick="deleteFeature(${feature.properties.db_id})">Delete</button>`;
            }
                                
            layer.bindPopup(popupContent);
        }
    }).addTo(map);
    
    // Listen for removals
    geoJsonLayer.on('pm:remove', handleFeatureDelete);

    featureLayers['main'] = geoJsonLayer;
}

function handleFeatureCreate(e) {
    const layer = e.layer;
    const geojson = layer.toGeoJSON();
    
    // Default properties
    const name = prompt("Enter feature name:");
    if (!name) {
        map.removeLayer(layer);
        return;
    }
    
    const activeTypes = Array.from(document.querySelectorAll('#layer-toggles input:checked')).map(i => i.value);
    // Suggest type based on what's active, default to Boundary
    const type = activeTypes.includes('Boundary') ? 'Boundary' : (activeTypes[0] || 'MapFeature');
    
    geojson.properties = {
        name: name,
        layer_type: type,
        is_map_feature: true
    };
    
    saveFeature(geojson, data => {
        geojson.properties.db_id = data.id;
        allFeatures.push(geojson);
        renderLayers();
    }, () => {
        map.removeLayer(layer);
    });
}

function handleFeatureEdit(e) {
    const layer = e.target;
    // update geometry
    const geojson = layer.toGeoJSON();
    
    saveFeature(geojson, null, () => {
        console.error("Save failed during edit");
    });
}

function handleFeatureDelete(e) {
    const layer = e.layer;
    if(layer.feature && layer.feature.properties && layer.feature.properties.is_map_feature) {
        deleteFeature(layer.feature.properties.db_id);
    } else {
        alert("Cannot delete this type of feature directly from map.");
        loadFeatures(); // reload
    }
}

function deleteFeature(id) {
    if(!confirm("Are you sure?")) return;
    
    fetch(`/api/map/features/${id}`, { method: 'DELETE' })
        .then(res => res.json())
        .then(data => {
            if(data.success) {
                allFeatures = allFeatures.filter(f => f.properties.db_id !== id || f.properties.is_map_feature !== true);
                renderLayers();
                map.closePopup();
            }
        });
}

function saveFeature(geojson, onSuccess, onFail) {
    const statusDiv = document.getElementById('save-status');
    statusDiv.textContent = 'Saving...';
    
    fetch('/api/map/features', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({ feature: geojson })
    })
    .then(res => res.json())
    .then(data => {
        if(data.success) {
            statusDiv.textContent = 'Saved.';
            setTimeout(() => statusDiv.textContent = '', 2000);
            if(onSuccess) onSuccess(data);
        } else {
            throw new Error(data.error);
        }
    })
    .catch(err => {
        statusDiv.textContent = 'Error saving.';
        console.error(err);
        if(onFail) onFail(err);
    });
}
