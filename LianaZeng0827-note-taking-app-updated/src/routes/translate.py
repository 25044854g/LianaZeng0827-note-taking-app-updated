from flask import Blueprint, request, jsonify
import os

translate_bp = Blueprint('translate', __name__)


@translate_bp.route('/translate', methods=['POST'])
def translate_text():
    """Proxy translate requests to Google Cloud Translate API.

    Expects JSON body: {"text": "...", "target": "zh"}
    Returns: {"translatedText": "..."}
    """
    data = request.json or {}
    text = data.get('text')
    target = data.get('target', 'zh')

    if not text:
        return jsonify({'error': 'text is required'}), 400

    # Lazy import so app can start even if package not installed
    try:
        from google.cloud import translate
    except Exception as e:
        return jsonify({'error': f'Google Translate client not available: {str(e)}'}), 500

    try:
        client = translate.TranslationServiceClient()
    except Exception as e:
        return jsonify({'error': f'Failed to create translation client: {str(e)}'}), 500

    project_id = os.environ.get('GOOGLE_CLOUD_PROJECT') or os.environ.get('GCLOUD_PROJECT') or os.environ.get('GOOGLE_PROJECT_ID')
    if not project_id:
        return jsonify({'error': 'Google Cloud project ID not configured in environment (set GOOGLE_CLOUD_PROJECT)'}), 500

    parent = f"projects/{project_id}/locations/global"

    try:
        response = client.translate_text(
            request={
                'parent': parent,
                'contents': [text],
                'mime_type': 'text/plain',
                'target_language_code': target,
            }
        )

        translated = ''
        if response.translations:
            translated = response.translations[0].translated_text

        return jsonify({'translatedText': translated})
    except Exception as e:
        return jsonify({'error': str(e)}), 500
