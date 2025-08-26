import json
from pathlib import Path

def testar_configuracao():
    """Testa se o arquivo de configuração está correto"""
    try:
        with open('config/transportadoras.json', 'r', encoding='utf-8') as f:
            config = json.load(f)
        
        print("✅ Arquivo JSON carregado com sucesso!")
        print(f"Chaves encontradas: {list(config.keys())}")
        
        if 'transportadoras' in config:
            print("✅ Chave 'transportadoras' encontrada!")
            print(f"Transportadoras: {list(config['transportadoras'].keys())}")
        else:
            print("❌ Chave 'transportadoras' NÃO encontrada!")
            
        return True
        
    except FileNotFoundError:
        print("❌ Arquivo config/transportadoras.json não encontrado!")
        return False
    except json.JSONDecodeError as e:
        print(f"❌ Erro ao decodificar JSON: {e}")
        return False

def testar_geojson():
    """Testa se o arquivo GeoJSON existe"""
    geojson_path = Path('data/estados_brasil.geojson')
    if geojson_path.exists():
        print("✅ Arquivo GeoJSON encontrado!")
        return True
    else:
        print("❌ Arquivo GeoJSON NÃO encontrado!")
        return False

if __name__ == "__main__":
    print("Testando configuração...")
    config_ok = testar_configuracao()
    
    print("\nTestando GeoJSON...")
    geojson_ok = testar_geojson()
    
    if config_ok and geojson_ok:
        print("\n🎉 Todos os testes passaram! Agora execute:")
        print("python scripts/gerar_mapa.py")
    else:
        print("\n❌ Alguns testes falharam. Corrija os problemas acima.")