import geopandas as gpd
from pathlib import Path

def verificar_colunas():
    """Verifica as colunas do arquivo GeoJSON"""
    data_path = Path('data/estados_brasil.geojson')
    gdf = gpd.read_file(data_path)
    
    print("Colunas disponíveis no GeoJSON:")
    for coluna in gdf.columns:
        print(f"- {coluna}")
    
    print(f"\nPrimeiras 5 linhas:")
    print(gdf.head())
    
    # Verificar se há uma coluna com nomes dos estados
    colunas_nome = [col for col in gdf.columns if 'name' in col.lower() or 'nome' in col.lower()]
    if colunas_nome:
        print(f"\nColunas possíveis para nomes: {colunas_nome}")
    else:
        print("\nNenhuma coluna com 'name' ou 'nome' encontrada")
    
    # Verificar se há uma coluna com siglas
    colunas_sigla = [col for col in gdf.columns if 'sigla' in col.lower() or 'uf' in col.lower() or 'abbrev' in col.lower()]
    if colunas_sigla:
        print(f"Colunas possíveis para siglas: {colunas_sigla}")

if __name__ == "__main__":
    verificar_colunas()