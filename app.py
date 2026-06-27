"""
Golden Dataset Generator - Web Application

Flask-based web application for generating benchmark datasets interactively.
"""

from flask import Flask, render_template, request, jsonify, send_file
from flask_cors import CORS
import json
import io
import os
from datetime import datetime

from generators import DatasetGenerator, DatasetValidator

app = Flask(__name__)
CORS(app)

# Load available schemas
SCHEMAS = {}
SCHEMAS_DIR = os.path.join(os.path.dirname(__file__), 'schemas')

def load_schemas():
    """Load all available schemas from schemas directory."""
    for filename in os.listdir(SCHEMAS_DIR):
        if filename.endswith('.json') and filename != 'README.md':
            filepath = os.path.join(SCHEMAS_DIR, filename)
            with open(filepath, 'r') as f:
                schema_name = filename.replace('-dataset.json', '').replace('.json', '')
                SCHEMAS[schema_name] = {
                    'name': schema_name,
                    'path': filepath,
                    'data': json.load(f)
                }

load_schemas()

@app.route('/')
def index():
    """Serve the main page."""
    return render_template('index.html')

@app.route('/api/schemas', methods=['GET'])
def get_schemas():
    """Get available schemas."""
    schemas_list = []
    for schema_key, schema_info in SCHEMAS.items():
        schemas_list.append({
            'id': schema_key,
            'name': schema_info['data']['metadata']['name'],
            'description': schema_info['data']['metadata']['description'],
            'field_count': len(schema_info['data']['schema']['fields']),
            'fields': [f['name'] for f in schema_info['data']['schema']['fields']]
        })
    return jsonify(schemas_list)

@app.route('/api/schema/<schema_id>', methods=['GET'])
def get_schema(schema_id):
    """Get detailed schema information."""
    if schema_id not in SCHEMAS:
        return jsonify({'error': 'Schema not found'}), 404

    schema = SCHEMAS[schema_id]['data']
    return jsonify({
        'name': schema['metadata']['name'],
        'version': schema['metadata']['version'],
        'description': schema['metadata']['description'],
        'fields': schema['schema']['fields'],
        'entity_name': schema['schema']['entity_name'],
        'use_cases': schema['metadata'].get('use_cases', [])
    })

@app.route('/api/generate', methods=['POST'])
def generate_dataset():
    """Generate a dataset based on provided parameters."""
    try:
        data = request.get_json()

        # Validate input
        schema_id = data.get('schema_id')
        size = data.get('size', 'small')
        count = data.get('count')
        seed = int(data.get('seed', 12345))
        validate = data.get('validate', True)

        if not schema_id:
            return jsonify({'error': 'schema_id is required'}), 400

        if schema_id not in SCHEMAS:
            return jsonify({'error': f'Schema {schema_id} not found'}), 404

        # Determine record count
        if count:
            record_count = int(count)
        else:
            size_config = {
                'small': 500,
                'medium': 50000,
                'large': 1000000
            }
            record_count = size_config.get(size, 500)

        # Generate dataset
        schema = SCHEMAS[schema_id]['data']
        generator = DatasetGenerator(schema, seed=seed)
        dataset = generator.generate_dataset(record_count)

        # Validate if requested
        validation_result = None
        if validate:
            validator = DatasetValidator(schema)
            is_valid, errors = validator.validate_dataset(dataset)
            validation_result = {
                'is_valid': is_valid,
                'error_count': len(errors),
                'errors': errors[:10],  # First 10 errors
                'has_more_errors': len(errors) > 10
            }

        # Prepare response (limit data preview to first 10 records)
        response = {
            'metadata': dataset['metadata'],
            'data': dataset['data'][:10],
            'total_records': len(dataset['data']),
            'sample_size': min(10, len(dataset['data'])),
            'validation': validation_result,
            'download_ready': True
        }

        # Store full dataset in session for download
        if 'datasets' not in app.__dict__:
            app.datasets = {}

        dataset_id = f"{schema_id}_{seed}_{int(datetime.now().timestamp() * 1000)}"
        app.datasets[dataset_id] = dataset
        response['dataset_id'] = dataset_id

        return jsonify(response)

    except ValueError as e:
        return jsonify({'error': f'Invalid value: {str(e)}'}), 400
    except Exception as e:
        return jsonify({'error': f'Generation failed: {str(e)}'}), 500

@app.route('/api/download/<dataset_id>', methods=['GET'])
def download_dataset(dataset_id):
    """Download generated dataset as JSON file."""
    try:
        if not hasattr(app, 'datasets') or dataset_id not in app.datasets:
            return jsonify({'error': 'Dataset not found'}), 404

        dataset = app.datasets[dataset_id]

        # Create JSON file
        json_data = json.dumps(dataset, indent=2)
        bytes_io = io.BytesIO(json_data.encode('utf-8'))

        return send_file(
            bytes_io,
            mimetype='application/json',
            as_attachment=True,
            download_name=f"dataset_{dataset_id}.json"
        )

    except Exception as e:
        return jsonify({'error': f'Download failed: {str(e)}'}), 500

@app.route('/api/sizes', methods=['GET'])
def get_sizes():
    """Get available dataset sizes."""
    return jsonify({
        'small': {
            'records': 500,
            'description': 'Development & unit testing',
            'generation_time': '< 1 second'
        },
        'medium': {
            'records': 50000,
            'description': 'Integration testing',
            'generation_time': '5-30 seconds'
        },
        'large': {
            'records': 1000000,
            'description': 'Performance benchmarking',
            'generation_time': '2-10 minutes'
        }
    })

@app.route('/api/health', methods=['GET'])
def health():
    """Health check endpoint."""
    return jsonify({
        'status': 'healthy',
        'schemas_loaded': len(SCHEMAS),
        'version': '1.0.0'
    })

@app.errorhandler(404)
def not_found(error):
    """Handle 404 errors."""
    return jsonify({'error': 'Not found'}), 404

@app.errorhandler(500)
def server_error(error):
    """Handle 500 errors."""
    return jsonify({'error': 'Internal server error'}), 500

if __name__ == '__main__':
    app.run(debug=True, host='0.0.0.0', port=5000)
