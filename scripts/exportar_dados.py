import json
import pandas as pd

def atualizar_configuracao(nova_config):
    """Atualiza o arquivo de configuração"""
    with open('../config/transportadoras.json', 'w', encoding='utf-8') as f:
        json.dump(nova_config, f, indent=4, ensure_ascii=False)

def ler_configuracao():
    """Lê o arquivo de configuração"""
    with open('../config/transportadoras.json', 'r', encoding='utf-8') as f:
        return json.load(f)

def interface_atualizacao():
    """Interface simples para atualizar configurações"""
    config = ler_configuracao()
    
    print("=== EDITOR DE TRANSPORTADORAS ===")
    print("\nTransportadoras atuais:")
    for i, (nome, info) in enumerate(config['transportadoras'].items(), 1):
        print(f"{i}. {nome} - Cor: {info['cor']}")
    
    opcao = input("\nDigite o número da transportadora para editar ou 'nova' para adicionar: ")
    
    if opcao.lower() == 'nova':
        nova_transportadora()
    elif opcao.isdigit():
        editar_transportadora(int(opcao) - 1, config)
    else:
        print("Opção inválida")

def nova_transportadora():
    """Adiciona nova transportadora"""
    config = ler_configuracao()
    
    nome = input("Nome da transportadora: ")
    cor = input("Cor (hexadecimal, ex: #FF0000): ")
    
    config['transportadoras'][nome] = {
        'cor': cor,
        'origens': {'SP': []}
    }
    
    atualizar_configuracao(config)
    print(f"Transportadora {nome} adicionada!")

def editar_transportadora(indice, config):
    """Edita transportadora existente"""
    transportadoras = list(config['transportadoras'].keys())
    
    if 0 <= indice < len(transportadoras):
        nome = transportadoras[indice]
        info = config['transportadoras'][nome]
        
        print(f"\nEditando {nome}:")
        print(f"Cor atual: {info['cor']}")
        print("Origens atuais:")
        for origem, estados in info['origens'].items():
            print(f"  {origem}: {', '.join(estados)}")
        
        nova_cor = input("Nova cor (enter para manter): ") or info['cor']
        
        config['transportadoras'][nome]['cor'] = nova_cor
        atualizar_configuracao(config)
        print("Transportadora atualizada!")
    else:
        print("Índice inválido")

if __name__ == "__main__":
    interface_atualizacao()