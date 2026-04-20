from flask import Blueprint, jsonify, request
from flask_login import login_required
from app.models import Zone, Plant, InventoryItem, MapFeature, db
import json

map_api = Blueprint('map_api', __name__, url_prefix='/api/map')

@map_api.route('/features', methods=['GET'])
@login_required
def get_features():
    features = []
    
    # 1. MapFeatures
    for mf in MapFeature.query.all():
        if mf.geojson:
            try:
                feature = json.loads(mf.geojson)
                if 'properties' not in feature:
                    feature['properties'] = {}
                feature['properties'].update({
                    'id': f'mf_{mf.id}',
                    'name': mf.name,
                    'layer_type': mf.layer_type,
                    'status': mf.status,
                    'is_map_feature': True,
                    'db_id': mf.id
                })
                features.append(feature)
            except Exception:
                pass

    # 2. Zones
    for zone in Zone.query.filter(Zone.geojson != None).all():
        try:
            feature = json.loads(zone.geojson)
            if 'properties' not in feature:
                feature['properties'] = {}
            feature['properties'].update({
                'id': f'zone_{zone.id}',
                'name': zone.name,
                'layer_type': 'Management Zone',
                'description': zone.description,
                'db_id': zone.id
            })
            features.append(feature)
        except Exception:
            pass

    # 3. Plants
    for plant in Plant.query.filter(Plant.geojson != None).all():
        try:
            feature = json.loads(plant.geojson)
            if 'properties' not in feature:
                feature['properties'] = {}
            feature['properties'].update({
                'id': f'plant_{plant.id}',
                'name': plant.name,
                'layer_type': 'Plant',
                'status': plant.status,
                'db_id': plant.id
            })
            features.append(feature)
        except Exception:
            pass

    # 4. Inventory items
    for item in InventoryItem.query.filter(InventoryItem.geojson != None).all():
        try:
            feature = json.loads(item.geojson)
            if 'properties' not in feature:
                feature['properties'] = {}
            feature['properties'].update({
                'id': f'inv_{item.id}',
                'name': item.item_name,
                'layer_type': 'Inventory',
                'condition': item.condition,
                'db_id': item.id
            })
            features.append(feature)
        except Exception:
            pass

    return jsonify({
        'type': 'FeatureCollection',
        'features': features
    })

@map_api.route('/features', methods=['POST'])
@login_required
def save_feature():
    data = request.json
    feature = data.get('feature')
    if not feature:
        return jsonify({'error': 'No feature provided'}), 400

    props = feature.get('properties', {})
    layer_type = props.get('layer_type', 'MapFeature')
    
    # Handle saving MapFeature
    if props.get('is_map_feature'):
        mf = None
        if props.get('db_id'):
            mf = MapFeature.query.get(props.get('db_id'))
            
        if not mf:
            mf = MapFeature(
                name=props.get('name', 'New Feature'),
                layer_type=layer_type,
                geometry_type=feature['geometry']['type'],
                status=props.get('status', 'Active')
            )
            db.session.add(mf)
            
        mf.name = props.get('name', mf.name)
        mf.layer_type = props.get('layer_type', mf.layer_type)
        mf.status = props.get('status', mf.status)
        mf.geojson = json.dumps(feature)
        
        db.session.commit()
        return jsonify({'success': True, 'id': mf.id, 'type': 'map_feature'})
        
    return jsonify({'error': 'Saving this type of feature is not implemented yet'}), 400

@map_api.route('/features/<int:id>', methods=['DELETE'])
@login_required
def delete_feature(id):
    mf = MapFeature.query.get_or_404(id)
    db.session.delete(mf)
    db.session.commit()
    return jsonify({'success': True})
