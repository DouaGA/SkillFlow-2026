#!/usr/bin/env python3
"""
FICHIER: api_ocr.py
ROLE: API Flask pour l'OCR avec analyseur intelligent
AUTEUR: [Votre Nom]
DATE: Avril 2026
VERSION: 1.0
"""

from flask import Flask, request, jsonify
from flask_cors import CORS
import os
import tempfile
import uuid
from datetime import datetime
import sys
import traceback

# Importer l'analyseur intelligent existant
sys.path.append(os.path.dirname(os.path.abspath(__file__)))
from analyseur_intelligent import AnalyseurIntelligent

app = Flask(__name__)
CORS(app, origins=['*'])  # Autoriser toutes les origines pour Power Automate/ngrok

# Initialiser l'analyseur
try:
    analyseur = AnalyseurIntelligent()
    print("✅ Analyseur OCR initialisé avec succès")
except Exception as e:
    print(f"❌ Erreur lors de l'initialisation de l'analyseur: {e}")
    analyseur = None

@app.route('/api/ping', methods=['GET'])
def ping():
    """Route de test pour vérifier que l'API est opérationnelle"""
    return jsonify({
        'status': 'ok',
        'timestamp': datetime.now().isoformat(),
        'message': 'API OCR prête à analyser les documents'
    })

@app.route('/api/analyser', methods=['POST'])
def analyser_document():
    """
    Analyser un document (PDF, JPG, PNG) et retourner les informations extraites
    """
    try:
        # Vérifier que l'analyseur est disponible
        if analyseur is None:
            return jsonify({
                'success': False,
                'erreur': 'Analyseur OCR non disponible',
                'message': 'L\'analyseur OCR n\'a pas pu être initialisé correctement'
            }), 500

        # Vérifier que le fichier est présent
        if 'fichier' not in request.files:
            return jsonify({
                'success': False,
                'erreur': 'Aucun fichier fourni',
                'message': 'Veuillez fournir un fichier dans le champ "fichier"'
            }), 400

        file = request.files['fichier']
        
        # Vérifier que le fichier a un nom
        if file.filename == '':
            return jsonify({
                'success': False,
                'erreur': 'Fichier sans nom',
                'message': 'Le fichier doit avoir un nom'
            }), 400

        # Vérifier l'extension du fichier
        allowed_extensions = {'pdf', 'jpg', 'jpeg', 'png'}
        file_extension = file.filename.lower().split('.')[-1] if '.' in file.filename else ''
        
        if file_extension not in allowed_extensions:
            return jsonify({
                'success': False,
                'erreur': 'Format de fichier non supporté',
                'message': f'Formats supportés: {", ".join(allowed_extensions)}',
                'extension': file_extension
            }), 400

        # Créer un fichier temporaire
        temp_dir = tempfile.gettempdir()
        temp_filename = f"ocr_temp_{uuid.uuid4().hex}_{file.filename}"
        temp_path = os.path.join(temp_dir, temp_filename)

        try:
            # Sauvegarder le fichier temporairement
            file.save(temp_path)
            print(f"📁 Fichier reçu: {file.filename} ({file_extension})")
            print(f"📁 Chemin temporaire: {temp_path}")

            # Analyser le document
            resultat = analyseur.analyser(temp_path)

            # Nettoyer le fichier temporaire
            if os.path.exists(temp_path):
                os.remove(temp_path)
                print(f"🧹 Fichier temporaire supprimé: {temp_path}")

            # Retourner le résultat
            return jsonify(resultat)

        except Exception as e:
            # Nettoyer le fichier temporaire en cas d'erreur
            if os.path.exists(temp_path):
                os.remove(temp_path)
            
            print(f"❌ Erreur lors de l'analyse: {str(e)}")
            traceback.print_exc()
            
            return jsonify({
                'success': False,
                'erreur': 'Erreur lors de l\'analyse',
                'message': str(e),
                'fichier': file.filename
            }), 500

    except Exception as e:
        print(f"❌ Erreur générale: {str(e)}")
        traceback.print_exc()
        
        return jsonify({
            'success': False,
            'erreur': 'Erreur interne du serveur',
            'message': str(e)
        }), 500

@app.route('/api/analyser-url', methods=['POST'])
def analyser_url():
    """
    Analyser un document à partir d'une URL (pour Power Automate)
    """
    try:
        if analyseur is None:
            return jsonify({
                'success': False,
                'erreur': 'Analyseur OCR non disponible'
            }), 500

        data = request.get_json()
        if not data or 'url' not in data:
            return jsonify({
                'success': False,
                'erreur': 'URL manquante',
                'message': 'Veuillez fournir une URL dans le champ "url"'
            }), 400

        file_url = data['url']
        print(f"🌐 Téléchargement du fichier depuis URL: {file_url}")

        # Télécharger le fichier
        try:
            import requests as py_requests
            response = py_requests.get(file_url, stream=True, timeout=30)
            if response.status_code != 200:
                return jsonify({
                    'success': False,
                    'erreur': f'Erreur de téléchargement (Status: {response.status_code})'
                }), 400
            
            # Nom de fichier temporaire
            temp_dir = tempfile.gettempdir()
            file_ext = file_url.split('?')[0].split('.')[-1] if '.' in file_url else 'pdf'
            if len(file_ext) > 4: file_ext = 'pdf' # Fallback
            
            temp_filename = f"ocr_url_{uuid.uuid4().hex}.{file_ext}"
            temp_path = os.path.join(temp_dir, temp_filename)
            
            # Sauvegarder
            with open(temp_path, 'wb') as f:
                for chunk in response.iter_content(chunk_size=8192):
                    f.write(chunk)
            
            # Analyser
            print(f"🔍 Analyse du fichier téléchargé: {temp_path}")
            resultat = analyseur.analyser(temp_path)
            
            # Nettoyer
            if os.path.exists(temp_path):
                os.remove(temp_path)
            
            return jsonify(resultat)
            
        except Exception as download_err:
            return jsonify({
                'success': False,
                'erreur': f'Erreur lors du traitement de l\'URL: {str(download_err)}'
            }), 500

    except Exception as e:
        print(f"❌ Erreur analyse URL: {str(e)}")
        return jsonify({
            'success': False,
            'erreur': 'Erreur interne',
            'message': str(e)
        }), 500

@app.route('/api/health', methods=['GET'])
def health_check():
    """Health check pour Power Automate"""
    return jsonify({
        'status': 'healthy',
        'timestamp': datetime.now().isoformat(),
        'analyseur_disponible': analyseur is not None,
        'version': '1.0'
    })

@app.errorhandler(413)
def file_too_large(e):
    """Erreur quand le fichier est trop volumineux"""
    return jsonify({
        'success': False,
        'erreur': 'Fichier trop volumineux',
        'message': 'La taille maximale du fichier est de 10MB',
        'max_size': '10MB'
    }), 413

@app.errorhandler(404)
def not_found(e):
    """Route non trouvée"""
    return jsonify({
        'success': False,
        'erreur': 'Route non trouvée',
        'message': 'Vérifiez l\'URL de l\'API'
    }), 404

@app.errorhandler(500)
def internal_error(e):
    """Erreur interne"""
    return jsonify({
        'success': False,
        'erreur': 'Erreur interne du serveur',
        'message': 'Une erreur inattendue est survenue'
    }), 500

if __name__ == '__main__':
    print("\n" + "="*80)
    print("🚀 DÉMARRAGE DE L'API OCR FLASK")
    print("="*80)
    print("📍 URL de base: http://localhost:5000")
    print("📍 Route principale: POST /api/analyser")
    print("📍 Test de connexion: GET /api/ping")
    print("📍 Health check: GET /api/health")
    print("="*80)
    print("\n💡 Pour Power Automate + ngrok:")
    print("   1. Démarrer cette API")
    print("   2. Lancer: ngrok http 5000")
    print("   3. Copier l'URL https://xxx.ngrok.io")
    print("   4. Utiliser cette URL dans Power Automate")
    print("="*80)
    
    # Démarrer le serveur Flask
    app.run(host='0.0.0.0', port=5000, debug=False)