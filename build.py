# build.py
import os
import subprocess
import sys
from pathlib import Path

def criar_executavel():
    print("🚀 Iniciando criação do executável...")
    
    # Comando PyInstaller
    comando = [
        'pyinstaller',
        '--onefile',
        '--windowed',
        '--name', 'MapaTransportadoras',
        '--add-data', 'config;config',
        '--add-data', 'data;data', 
        '--add-data', 'scripts;scripts',
        '--hidden-import', 'pandas',
        '--hidden-import', 'geopandas',
        '--hidden-import', 'matplotlib',
        '--hidden-import', 'plotly',
        '--hidden-import', 'kaleido',
        '--hidden-import', 'openpyxl',
        '--hidden-import', 'tkinter',
        'main.py'
    ]
    
    try:
        print("📦 Executando PyInstaller...")
        result = subprocess.run(comando, capture_output=True, text=True)
        
        if result.returncode == 0:
            print("✅ Executável criado com sucesso!")
            print("📁 Arquivo: dist/MapaTransportadoras.exe")
        else:
            print("❌ Erro ao criar executável:")
            print(result.stderr)
            
    except Exception as e:
        print(f"❌ Erro: {e}")

if __name__ == "__main__":
    criar_executavel()