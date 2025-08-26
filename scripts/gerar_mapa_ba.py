import json
import geopandas as gpd
import pandas as pd
import matplotlib.pyplot as plt
import os
from pathlib import Path
# Obter pasta de saída da variável de ambiente
pasta_saida = Path(os.getenv('PASTA_SAIDA', 'output'))
prefixo = os.getenv('PREFIXO_ARQUIVO', 'ba')
pasta_saida.mkdir(exist_ok=True)
def carregar_configuracao_ba():
    """Carrega a configuração BA"""
    script_dir = Path(__file__).parent
    config_path = script_dir.parent / 'config' / 'transportadoras_ba.json'
    
    with open(config_path, 'r', encoding='utf-8') as f:
        return json.load(f)
def carregar_configuracao_redespacho():
    """Carrega a configuração de redespacho separadamente"""
    script_dir = Path(__file__).parent
    config_path = script_dir.parent / 'config' / 'transportadoras_redespacho.json'
    
    if config_path.exists():
        with open(config_path, 'r', encoding='utf-8') as f:
            return json.load(f)
    return {"redespachos": {}}
def carregar_geometria_estados():
    """Carrega a geometria dos estados brasileiros"""
    script_dir = Path(__file__).parent
    data_path = script_dir.parent / 'data' / 'estados_brasil.geojson'
    
    gdf = gpd.read_file(data_path)
    print(f"Estados carregados: {len(gdf)}")
    return gdf
def processar_dados_ba(config_ba, config_redespacho, gdf):
    """Processa os dados para origem BA considerando redespacho"""
    estado_transportadora = {}
    
    # Primeiro: processar todas as transportadoras BA normais
    for transportadora, info in config_ba['transportadoras'].items():
        for origem, estados in info['origens'].items():
            for estado in estados:
                if estado not in estado_transportadora:
                    estado_transportadora[estado] = []
                estado_transportadora[estado].append(transportadora)
    
    # Atribuir a transportadora principal (primeira da lista) e a cor
    gdf['transportadora'] = gdf['sigla'].map(lambda x: estado_transportadora.get(x, ['Nenhuma'])[0])
    gdf['cor'] = gdf['transportadora'].map(lambda x: config_ba['transportadoras'].get(x, {}).get('cor', '#CCCCCC'))
    
    # Segundo: SOBRESCREVER com redespacho se existir
    if 'redespachos' in config_redespacho:
        for estado, transportadoras in config_redespacho['redespachos'].items():
            mask = gdf['sigla'] == estado
            if mask.any():
                # Usar a última transportadora da lista (normalmente a que faz a entrega final)
                transportadora_entrega = transportadoras[-1]
                if transportadora_entrega in config_ba['transportadoras']:
                    gdf.loc[mask, 'cor'] = config_ba['transportadoras'][transportadora_entrega]['cor']
                gdf.loc[mask, 'transportadora'] = ' + '.join(transportadoras)
    
    return gdf
def gerar_mapa_matplotlib_ba(gdf, config_ba, config_redespacho):
    """Gera mapa estático para origem BA"""
    fig, ax = plt.subplots(1, 1, figsize=(15, 12))
    
    # Plotar todos os estados com cores base
    gdf.plot(color=gdf['cor'], ax=ax, edgecolor='black', linewidth=0.5)
    
    # Destacar borda dos estados com redespacho
    if 'redespachos' in config_redespacho and config_redespacho['redespachos']:
        estados_redespacho = list(config_redespacho['redespachos'].keys())
        gdf_redespacho = gdf[gdf['sigla'].isin(estados_redespacho)]
        if not gdf_redespacho.empty:
            # Usar o método boundary do GeoDataFrame para plotar as bordas
            gdf_redespacho.boundary.plot(ax=ax, color='yellow', linewidth=3, alpha=0.8)
    
    # Adicionar siglas dos estados
    for idx, row in gdf.iterrows():
        try:
            centro = row.geometry.centroid
            ax.text(centro.x, centro.y, row['sigla'], 
                    fontsize=8, weight='bold', ha='center', va='center',
                    bbox=dict(boxstyle="round,pad=0.3", facecolor='white', alpha=0.7))
        except:
            pass
    
    # Criar legenda
    from matplotlib.patches import Patch
    legend_elements = []
    
    # Adicionar cores das transportadoras
    cores_utilizadas = gdf['cor'].unique()
    for cor in cores_utilizadas:
        # Encontrar o nome da transportadora para esta cor
        transportadora = gdf[gdf['cor'] == cor]['transportadora'].iloc[0]
        legend_elements.append(Patch(facecolor=cor, label=transportadora))
    
    # Adicionar indicação de redespacho
    if 'redespachos' in config_redespacho and config_redespacho['redespachos']:
        legend_elements.append(Patch(facecolor='none', edgecolor='yellow', linewidth=2, 
                                    label='Estados com Redespacho (Borda Amarela)'))
    
    ax.legend(handles=legend_elements, loc='lower right', title='Legenda')
    ax.set_title('Mapa de Cobertura - Origem BA', fontsize=16)
    ax.axis('off')
    
    # Salvar mapa
    png_path = pasta_saida / f'mapa_{prefixo}.png'
    plt.savefig(png_path, dpi=300, bbox_inches='tight')
    print(f"Mapa PNG salvo: {png_path}")
    
    plt.close()
    
    return fig
def gerar_relatorio_excel_ba(gdf, config_ba, config_redespacho):
    """Gera relatório em Excel"""
    dados_relatorio = []
    estados_redespacho = list(config_redespacho.get('redespachos', {}).keys())
    
    for idx, row in gdf.iterrows():
        estado = row['sigla']
        nome_estado = row['name']
        transportadora = row['transportadora']
        cor = row['cor']
        
        if estado in estados_redespacho:
            redespacho_info = config_redespacho['redespachos'][estado]
            dados_relatorio.append({
                'Estado': estado,
                'Nome Estado': nome_estado,
                'Transportadora': transportadora,
                'Redespacho': 'Sim',
                'Transportadoras Redespacho': ' + '.join(redespacho_info),
                'Cor no Mapa': cor
            })
        else:
            dados_relatorio.append({
                'Estado': estado,
                'Nome Estado': nome_estado,
                'Transportadora': transportadora,
                'Redespacho': 'Não',
                'Transportadoras Redespacho': '-',
                'Cor no Mapa': cor
            })
    
    df_relatorio = pd.DataFrame(dados_relatorio)
    excel_path = pasta_saida / f'relatorio_{prefixo}.xlsx'
    
    try:
        df_relatorio.to_excel(excel_path, index=False)
        print(f"Excel salvo: {excel_path}")
    except Exception as e:
        print(f"Erro ao salvar Excel: {e}")
        csv_path = pasta_saida / f'relatorio_{prefixo}.csv'
        df_relatorio.to_csv(csv_path, index=False, encoding='utf-8')
        print(f"CSV salvo: {csv_path}")
    
    return df_relatorio
def main():
    """Função principal"""
    print("Iniciando geração do mapa BA...")
    
    try:
        # Carregar configurações
        config_ba = carregar_configuracao_ba()
        config_redespacho = carregar_configuracao_redespacho()
        
        print("Configuração BA carregada:")
        print(f" - Transportadoras: {list(config_ba['transportadoras'].keys())}")
        
        if 'redespachos' in config_redespacho and config_redespacho['redespachos']:
            print(f" - Redespachos encontrados: {config_redespacho['redespachos']}")
            print(f" - Estados com redespacho: {list(config_redespacho['redespachos'].keys())}")
        else:
            print(" - Nenhum redespacho configurado")
        
        gdf = carregar_geometria_estados()
        print(f"Mapa carregado: {len(gdf)} estados")
        
        gdf = processar_dados_ba(config_ba, config_redespacho, gdf)
        print("Dados processados")
        
        print("Gerando mapa...")
        gerar_mapa_matplotlib_ba(gdf, config_ba, config_redespacho)
        print("Mapa gerado!")
        
        print("Gerando relatório...")
        gerar_relatorio_excel_ba(gdf, config_ba, config_redespacho)
        print("Relatório gerado!")
        
        print("✅ Processamento concluído com sucesso!")
        
    except Exception as e:
        print(f"❌ Erro: {e}")
        import traceback
        traceback.print_exc()
if __name__ == "__main__":
    main()