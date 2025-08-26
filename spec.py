# spec.py
import os
from pathlib import Path

# Configurações para o PyInstaller
def get_pyinstaller_config():
    return {
        'name': 'MapaTransportadoras',
        'onefile': True,
        'windowed': True,  # Não mostra terminal
        'icon': None,  # Pode adicionar um ícone .ico depois
        'add_data': [
            ('config', 'config'),
            ('data', 'data'), 
            ('scripts', 'scripts')
        ],
        'hidden_imports': [
            'pandas', 'geopandas', 'matplotlib', 'plotly',
            'kaleido', 'openpyxl', 'tkinter', 'json',
            'pathlib', 'subprocess', 'sys', 'os'
        ]
    }