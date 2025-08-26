import json
import geopandas as gpd
import pandas as pd
import matplotlib.pyplot as plt
import plotly.express as px
import plotly.graph_objects as go
import os
from pathlib import Path

# Obter pasta de saída da variável de ambiente
pasta_saida = Path(os.getenv('PASTA_SAIDA', 'output'))
prefixo = os.getenv('PREFIXO_ARQUIVO', 'sp')
pasta_saida.mkdir(exist_ok=True)

def carregar_configuracao():
    """Carrega a configuração das transportadoras"""
    script_dir = Path(__file__).parent
    config_path = script_dir.parent / 'config' / 'transportadoras.json'
    
    with open(config_path, 'r', encoding='utf-8') as f:
        return json.load(f)

def carregar_geometria_estados():
    """Carrega a geometria dos estados brasileiros"""
    script_dir = Path(__file__).parent
    data_path = script_dir.parent / 'data' / 'estados_brasil.geojson'
    
    return gpd.read_file(data_path)

def processar_dados(config, gdf):
    """Processa os dados e atribui transportadoras aos estados"""
    estado_transportadora = {}
    
    for transportadora, info in config['transportadoras'].items():
        for origem, estados in info['origens'].items():
            for estado in estados:
                if estado not in estado_transportadora:
                    estado_transportadora[estado] = []
                estado_transportadora[estado].append({
                    'transportadora': transportadora,
                    'origem': origem
                })
    
    gdf['transportadoras'] = gdf['sigla'].map(estado_transportadora)
    gdf['cor_principal'] = None
    gdf['nome_transportadora'] = None
    
    for idx, row in gdf.iterrows():
        if row['transportadoras']:
            transportadoras_origem_padrao = [
                t for t in row['transportadoras'] 
                if t['origem'] == config['origem_padrao']
            ]
            
            if transportadoras_origem_padrao:
                transportadora_principal = transportadoras_origem_padrao[0]['transportadora']
            else:
                transportadora_principal = row['transportadoras'][0]['transportadora']
            
            gdf.at[idx, 'cor_principal'] = config['transportadoras'][transportadora_principal]['cor']
            gdf.at[idx, 'nome_transportadora'] = transportadora_principal
        else:
            gdf.at[idx, 'cor_principal'] = '#CCCCCC'
            gdf.at[idx, 'nome_transportadora'] = 'Nenhuma'
    
    return gdf

def gerar_mapa_interativo(gdf, config):
    """Gera mapa interativo com Plotly"""
    legenda_transportadoras = {}
    for transportadora, info in config['transportadoras'].items():
        legenda_transportadoras[info['cor']] = transportadora
    legenda_transportadoras['#CCCCCC'] = 'Nenhuma'
    
    fig = px.choropleth(
        gdf,
        geojson=gdf.geometry,
        locations=gdf.index,
        color='nome_transportadora',
        color_discrete_map=legenda_transportadoras,
        hover_name='name',
        hover_data={'sigla': True},
        labels={'nome_transportadora': 'Transportadora'}
    )
    
    for idx, row in gdf.iterrows():
        centro = row.geometry.centroid
        fig.add_trace(go.Scattergeo(
            lon=[centro.x],
            lat=[centro.y],
            text=row['sigla'],
            mode='text',
            textfont=dict(size=10, color='black', weight='bold'),
            showlegend=False,
            hoverinfo='skip'
        ))
    
    fig.update_geos(fitbounds="locations", visible=False)
    fig.update_layout(
        title_text='Mapa de Cobertura - Origem SP',
        title_x=0.5,
        width=1200,
        height=900,
        legend_title_text='Transportadoras'
    )
    
    html_path = pasta_saida / f'mapa_{prefixo}.html'
    pdf_path = pasta_saida / f'mapa_{prefixo}.pdf'
    
    fig.write_html(html_path)
    print(f"HTML salvo: {html_path}")
    
    try:
        fig.write_image(pdf_path)
        print(f"PDF salvo: {pdf_path}")
    except Exception as e:
        print(f"Não foi possível salvar PDF: {e}")
    
    return fig

def gerar_mapa_matplotlib(gdf, config):
    """Gera mapa estático"""
    fig, ax = plt.subplots(1, 1, figsize=(15, 12))
    
    gdf.plot(color=gdf['cor_principal'], ax=ax, edgecolor='black', linewidth=0.5)
    
    for idx, row in gdf.iterrows():
        centro = row.geometry.centroid
        ax.text(centro.x, centro.y, row['sigla'], 
                fontsize=8, weight='bold', ha='center', va='center',
                bbox=dict(boxstyle="round,pad=0.3", facecolor='white', alpha=0.7))
    
    from matplotlib.patches import Patch
    legend_elements = []
    for transportadora, info in config['transportadoras'].items():
        legend_elements.append(Patch(facecolor=info['cor'], label=transportadora))
    legend_elements.append(Patch(facecolor='#CCCCCC', label='Nenhuma'))
    
    ax.legend(handles=legend_elements, loc='lower right', title='Transportadoras')
    ax.set_title('Mapa de Cobertura - Origem SP', fontsize=16)
    ax.axis('off')
    
    # Salvar em PNG (alta qualidade) e PDF
    png_path = pasta_saida / f'mapa_{prefixo}.png'
    pdf_path = pasta_saida / f'mapa_{prefixo}_static.pdf'
    
    plt.savefig(png_path, dpi=300, bbox_inches='tight')
    print(f"Mapa PNG salvo: {png_path}")
    
    plt.savefig(pdf_path, bbox_inches='tight')
    print(f"Mapa PDF estático salvo: {pdf_path}")
    
    plt.close()
    
    return fig

def gerar_relatorio_excel(gdf, config):
    """Gera relatório em Excel"""
    dados_relatorio = []
    
    for _, row in gdf.iterrows():
        if row['transportadoras']:
            for info in row['transportadoras']:
                dados_relatorio.append({
                    'Estado': row['sigla'],
                    'Nome Estado': row['name'],
                    'Transportadora': info['transportadora'],
                    'Origem': info['origem'],
                    'Cor': config['transportadoras'][info['transportadora']]['cor']
                })
        else:
            dados_relatorio.append({
                'Estado': row['sigla'],
                'Nome Estado': row['name'],
                'Transportadora': 'Nenhuma',
                'Origem': '',
                'Cor': '#CCCCCC'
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
    print("Iniciando geração do mapa SP...")
    
    config = carregar_configuracao()
    gdf = carregar_geometria_estados()
    gdf = processar_dados(config, gdf)
    
    print("Gerando mapa interativo...")
    try:
        gerar_mapa_interativo(gdf, config)
        print("Mapa interativo gerado!")
    except Exception as e:
        print(f"Erro no mapa interativo: {e}")
    
    print("Gerando mapa estático...")
    try:
        gerar_mapa_matplotlib(gdf, config)
        print("Mapa estático gerado!")
    except Exception as e:
        print(f"Erro no mapa estático: {e}")
    
    print("Gerando relatório...")
    try:
        gerar_relatorio_excel(gdf, config)
        print("Relatório gerado!")
    except Exception as e:
        print(f"Erro no relatório: {e}")
    
    print("✅ Processamento concluído!")

if __name__ == "__main__":
    main()