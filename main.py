import tkinter as tk
from tkinter import ttk, messagebox, filedialog
import json
import subprocess
import sys
import os
from pathlib import Path

class EditorTransportadoras:
    def __init__(self, root):
        self.root = root
        self.root.title("Editor de Transportadoras - Mapa do Brasil")
        self.root.geometry("1200x800")
        
        self.pasta_saida = Path("output")
        self.config_file_sp = Path("config/transportadoras.json")
        self.config_file_ba = Path("config/transportadoras_ba.json")
        self.config_redespacho = Path("config/transportadoras_redespacho.json")
        
        self.criar_interface_com_abas()
        self.carregar_dados()
    
    def criar_interface_com_abas(self):
        # Notebook (abas)
        self.notebook = ttk.Notebook(self.root)
        self.notebook.pack(fill='both', expand=True, padx=10, pady=10)
        
        # Aba Origem SP
        self.aba_sp = ttk.Frame(self.notebook, padding="10")
        self.notebook.add(self.aba_sp, text="📍 Origem SP")
        
        # Aba Origem BA
        self.aba_ba = ttk.Frame(self.notebook, padding="10")
        self.notebook.add(self.aba_ba, text="📍 Origem BA")
        
        # Aba Redespacho
        self.aba_redespacho = ttk.Frame(self.notebook, padding="10")
        self.notebook.add(self.aba_redespacho, text="🔄 Redespacho")
        
        self.criar_aba_sp()
        self.criar_aba_ba()
        self.criar_aba_redespacho()
        
        # Frame inferior com botões gerais
        frame_botoes = ttk.Frame(self.root)
        frame_botoes.pack(fill='x', padx=10, pady=5)
        
        ttk.Button(frame_botoes, text="📁 Selecionar Pasta de Saída", 
                  command=self.selecionar_pasta_saida).pack(side=tk.LEFT, padx=5)
        
        self.pasta_label = ttk.Label(frame_botoes, text=f"Pasta: {self.pasta_saida}")
        self.pasta_label.pack(side=tk.LEFT, padx=10)
        
        ttk.Button(frame_botoes, text="🗺️ Gerar Mapa SP", 
                  command=lambda: self.gerar_mapa("sp")).pack(side=tk.RIGHT, padx=5)
        ttk.Button(frame_botoes, text="🗺️ Gerar Mapa BA", 
                  command=lambda: self.gerar_mapa("ba")).pack(side=tk.RIGHT, padx=5)
    
    def criar_aba_sp(self):
        """Interface para origem SP"""
        # Lista de transportadoras SP
        frame_lista = ttk.Frame(self.aba_sp)
        frame_lista.grid(row=0, column=0, sticky='nsew', padx=(0, 10))
        
        ttk.Label(frame_lista, text="Transportadoras SP:").pack(anchor=tk.W)
        self.lista_transp_sp = tk.Listbox(frame_lista, height=15, width=25)
        self.lista_transp_sp.pack(fill='both', expand=True)
        self.lista_transp_sp.bind('<<ListboxSelect>>', lambda e: self.selecionar_transportadora('sp'))
        
        # Frame de edição SP
        frame_edicao = ttk.LabelFrame(self.aba_sp, text="Editar Transportadora SP", padding="10")
        frame_edicao.grid(row=0, column=1, sticky='nsew')
        
        self.criar_campos_edicao(frame_edicao, 'sp')
        
        self.aba_sp.columnconfigure(1, weight=1)
        self.aba_sp.rowconfigure(0, weight=1)
    
    def criar_aba_ba(self):
        """Interface para origem BA"""
        # Lista de transportadoras BA
        frame_lista = ttk.Frame(self.aba_ba)
        frame_lista.grid(row=0, column=0, sticky='nsew', padx=(0, 10))
        
        ttk.Label(frame_lista, text="Transportadoras BA:").pack(anchor=tk.W)
        self.lista_transp_ba = tk.Listbox(frame_lista, height=15, width=25)
        self.lista_transp_ba.pack(fill='both', expand=True)
        self.lista_transp_ba.bind('<<ListboxSelect>>', lambda e: self.selecionar_transportadora('ba'))
        
        # Frame de edição BA
        frame_edicao = ttk.LabelFrame(self.aba_ba, text="Editar Transportadora BA", padding="10")
        frame_edicao.grid(row=0, column=1, sticky='nsew')
        
        self.criar_campos_edicao(frame_edicao, 'ba')
        
        self.aba_ba.columnconfigure(1, weight=1)
        self.aba_ba.rowconfigure(0, weight=1)
    
    def criar_campos_edicao(self, parent, tipo):
        """Cria campos de edição para SP ou BA"""
        # Variáveis para cada aba
        if tipo == 'sp':
            self.nome_var_sp = tk.StringVar()
            self.cor_var_sp = tk.StringVar()
            self.origens_text_sp = tk.Text(parent, height=8, width=50)
            lista_widget = self.lista_transp_sp
        else:
            self.nome_var_ba = tk.StringVar()
            self.cor_var_ba = tk.StringVar()
            self.origens_text_ba = tk.Text(parent, height=8, width=50)
            lista_widget = self.lista_transp_ba
        
        # Campos comuns
        ttk.Label(parent, text="Nome:").grid(row=0, column=0, sticky=tk.W, pady=2)
        entry_nome = ttk.Entry(parent, textvariable=self.nome_var_sp if tipo == 'sp' else self.nome_var_ba, width=30)
        entry_nome.grid(row=0, column=1, pady=2, padx=(5, 0))
        
        ttk.Label(parent, text="Cor (hex):").grid(row=1, column=0, sticky=tk.W, pady=2)
        entry_cor = ttk.Entry(parent, textvariable=self.cor_var_sp if tipo == 'sp' else self.cor_var_ba, width=30)
        entry_cor.grid(row=1, column=1, pady=2, padx=(5, 0))
        
        ttk.Button(parent, text="🎨 Selecionar Cor", 
                  command=lambda: self.selecionar_cor(tipo)).grid(row=1, column=2, padx=5)
        
        ttk.Label(parent, text="Origem -> Estados (ex: BA: AM,PA):").grid(row=2, column=0, columnspan=3, sticky=tk.W, pady=(10, 2))
        
        text_widget = self.origens_text_sp if tipo == 'sp' else self.origens_text_ba
        text_widget.grid(row=3, column=0, columnspan=3, sticky='nsew', pady=2)
        
        # Botões
        frame_botoes = ttk.Frame(parent)
        frame_botoes.grid(row=4, column=0, columnspan=3, pady=10)
        
        ttk.Button(frame_botoes, text="➕ Nova", 
                  command=lambda: self.nova_transportadora(tipo)).pack(side=tk.LEFT, padx=2)
        ttk.Button(frame_botoes, text="💾 Salvar", 
                  command=lambda: self.salvar_transportadora(tipo)).pack(side=tk.LEFT, padx=2)
        ttk.Button(frame_botoes, text="🗑️ Excluir", 
                  command=lambda: self.excluir_transportadora(tipo)).pack(side=tk.LEFT, padx=2)
        ttk.Button(frame_botoes, text="📋 Duplicar", 
                  command=lambda: self.duplicar_transportadora(tipo)).pack(side=tk.LEFT, padx=2)
        ttk.Button(frame_botoes, text="💾 Salvar Tudo", 
                  command=self.salvar_tudo).pack(side=tk.LEFT, padx=2)
        
        parent.columnconfigure(1, weight=1)
        parent.rowconfigure(3, weight=1)
    
    def criar_aba_redespacho(self):
        """Interface para redespacho"""
        ttk.Label(self.aba_redespacho, text="Estado -> Transportadoras (ex: AC: Fedex,Amazon):", 
                 font=('Arial', 10, 'bold')).pack(anchor=tk.W, pady=(0, 5))
        
        self.redesp_text = tk.Text(self.aba_redespacho, height=10, width=80)
        self.redesp_text.pack(fill='x', pady=5)
        
        ttk.Button(self.aba_redespacho, text="💾 Salvar Configuração de Redespacho", 
                  command=self.salvar_redespacho).pack(pady=10)
        
        ttk.Label(self.aba_redespacho, text="Exemplo: AC: Fedex,Amazon\nDF: Fedex,Amazon\nMS: Fedex,Amazon", 
                 font=('Arial', 9), foreground='gray').pack(anchor=tk.W)
    
    def carregar_dados(self):
        """Carrega dados de SP, BA e redespacho"""
        try:
            # Carregar SP
            if self.config_file_sp.exists():
                with open(self.config_file_sp, 'r', encoding='utf-8') as f:
                    self.dados_sp = json.load(f)
            else:
                self.dados_sp = {"transportadoras": {}, "origem_padrao": "SP"}
            
            # Carregar BA
            if self.config_file_ba.exists():
                with open(self.config_file_ba, 'r', encoding='utf-8') as f:
                    self.dados_ba = json.load(f)
            else:
                self.dados_ba = {"transportadoras": {}, "origem_padrao": "BA"}
            
            # Carregar redespacho
            if self.config_redespacho.exists():
                with open(self.config_redespacho, 'r', encoding='utf-8') as f:
                    self.dados_redespacho = json.load(f)
                    if 'redespachos' in self.dados_redespacho:
                        redesp_text = ""
                        for estado, transportadoras in self.dados_redespacho['redespachos'].items():
                            redesp_text += f"{estado}: {','.join(transportadoras)}\n"
                        self.redesp_text.delete(1.0, tk.END)
                        self.redesp_text.insert(1.0, redesp_text)
            
            self.atualizar_listas()
            
        except Exception as e:
            messagebox.showerror("Erro", f"Erro ao carregar configuração: {e}")
            self.dados_sp = {"transportadoras": {}, "origem_padrao": "SP"}
            self.dados_ba = {"transportadoras": {}, "origem_padrao": "BA"}
    
    def atualizar_listas(self):
        """Atualiza ambas as listas de transportadoras"""
        self.lista_transp_sp.delete(0, tk.END)
        for nome in self.dados_sp['transportadoras'].keys():
            self.lista_transp_sp.insert(tk.END, nome)
        
        self.lista_transp_ba.delete(0, tk.END)
        for nome in self.dados_ba['transportadoras'].keys():
            self.lista_transp_ba.insert(tk.END, nome)
    
    def selecionar_transportadora(self, tipo):
        """Seleciona transportadora da lista SP ou BA"""
        if tipo == 'sp':
            lista = self.lista_transp_sp
            dados = self.dados_sp
            nome_var = self.nome_var_sp
            cor_var = self.cor_var_sp
            texto = self.origens_text_sp
        else:
            lista = self.lista_transp_ba
            dados = self.dados_ba
            nome_var = self.nome_var_ba
            cor_var = self.cor_var_ba
            texto = self.origens_text_ba
        
        selection = lista.curselection()
        if selection:
            nome = lista.get(selection[0])
            transp = dados['transportadoras'][nome]
            
            nome_var.set(nome)
            cor_var.set(transp['cor'])
            
            # Format origens
            origens_text = ""
            for origem, estados in transp['origens'].items():
                origens_text += f"{origem}: {','.join(estados)}\n"
            texto.delete(1.0, tk.END)
            texto.insert(1.0, origens_text)
    
    def selecionar_cor(self, tipo):
        """Seleciona cor para SP ou BA"""
        from tkinter import colorchooser
        if tipo == 'sp':
            cor = colorchooser.askcolor(initialcolor=self.cor_var_sp.get())
            if cor[1]:
                self.cor_var_sp.set(cor[1])
        else:
            cor = colorchooser.askcolor(initialcolor=self.cor_var_ba.get())
            if cor[1]:
                self.cor_var_ba.set(cor[1])
    
    def nova_transportadora(self, tipo):
        """Nova transportadora para SP ou BA"""
        if tipo == 'sp':
            self.nome_var_sp.set("")
            self.cor_var_sp.set("#FF0000")
            self.origens_text_sp.delete(1.0, tk.END)
            self.origens_text_sp.insert(1.0, "SP: ")
        else:
            self.nome_var_ba.set("")
            self.cor_var_ba.set("#FF0000")
            self.origens_text_ba.delete(1.0, tk.END)
            self.origens_text_ba.insert(1.0, "BA: ")
    
    def salvar_transportadora(self, tipo):
        """Salva transportadora para SP ou BA"""
        if tipo == 'sp':
            nome = self.nome_var_sp.get().strip()
            cor = self.cor_var_sp.get().strip()
            texto = self.origens_text_sp
            dados = self.dados_sp
        else:
            nome = self.nome_var_ba.get().strip()
            cor = self.cor_var_ba.get().strip()
            texto = self.origens_text_ba
            dados = self.dados_ba
        
        if not nome or not cor:
            messagebox.showerror("Erro", "Nome e cor são obrigatórios!")
            return
        
        # Processar origens
        origens_text = texto.get(1.0, tk.END).strip()
        origens = {}
        
        for linha in origens_text.split('\n'):
            if ':' in linha:
                origem, estados_str = linha.split(':', 1)
                origem = origem.strip()
                estados = [e.strip() for e in estados_str.split(',') if e.strip()]
                if origem and estados:
                    origens[origem] = estados
        
        if not origens:
            messagebox.showerror("Erro", "É necessário definir pelo menos uma origem com estados!")
            return
        
        # Salvar dados
        dados['transportadoras'][nome] = {
            "cor": cor,
            "origens": origens
        }
        
        self.atualizar_listas()
        messagebox.showinfo("Sucesso", f"Transportadora '{nome}' salva com sucesso!")
    
    def excluir_transportadora(self, tipo):
        """Exclui transportadora de SP ou BA"""
        if tipo == 'sp':
            lista = self.lista_transp_sp
            dados = self.dados_sp
            nome_var = self.nome_var_sp
            cor_var = self.cor_var_sp
            texto = self.origens_text_sp
        else:
            lista = self.lista_transp_ba
            dados = self.dados_ba
            nome_var = self.nome_var_ba
            cor_var = self.cor_var_ba
            texto = self.origens_text_ba
        
        selection = lista.curselection()
        if not selection:
            return
            
        nome = lista.get(selection[0])
        if messagebox.askyesno("Confirmar", f"Excluir transportadora '{nome}'?"):
            del dados['transportadoras'][nome]
            self.atualizar_listas()
            nome_var.set("")
            cor_var.set("")
            texto.delete(1.0, tk.END)
    
    def duplicar_transportadora(self, tipo):
        """Duplica transportadora em SP ou BA"""
        if tipo == 'sp':
            lista = self.lista_transp_sp
            dados = self.dados_sp
        else:
            lista = self.lista_transp_ba
            dados = self.dados_ba
        
        selection = lista.curselection()
        if not selection:
            return
            
        nome_original = lista.get(selection[0])
        novo_nome = f"{nome_original}_copia"
        
        if novo_nome in dados['transportadoras']:
            messagebox.showerror("Erro", "Já existe uma cópia desta transportadora!")
            return
        
        dados['transportadoras'][novo_nome] = dados['transportadoras'][nome_original].copy()
        self.atualizar_listas()
        messagebox.showinfo("Sucesso", f"Transportadora duplicada como '{novo_nome}'")
    
    def salvar_tudo(self):
        """Salva todas as configurações"""
        try:
            # Salvar SP
            self.config_file_sp.parent.mkdir(exist_ok=True)
            with open(self.config_file_sp, 'w', encoding='utf-8') as f:
                json.dump(self.dados_sp, f, indent=2, ensure_ascii=False)
            
            # Salvar BA
            with open(self.config_file_ba, 'w', encoding='utf-8') as f:
                json.dump(self.dados_ba, f, indent=2, ensure_ascii=False)
            
            messagebox.showinfo("Sucesso", "Todas as configurações salvas com sucesso!")
            
        except Exception as e:
            messagebox.showerror("Erro", f"Erro ao salvar: {e}")
    
    def salvar_redespacho(self):
        """Salva configuração de redespacho"""
        try:
            redesp_text = self.redesp_text.get(1.0, tk.END).strip()
            redespachos = {}
            
            for linha in redesp_text.split('\n'):
                if ':' in linha:
                    estado, transportadoras_str = linha.split(':', 1)
                    estado = estado.strip().upper()
                    transportadoras = [t.strip() for t in transportadoras_str.split(',') if t.strip()]
                    if estado and transportadoras:
                        redespachos[estado] = transportadoras
            
            # Carregar configuração base do redespacho
            if self.config_redespacho.exists():
                with open(self.config_redespacho, 'r', encoding='utf-8') as f:
                    dados = json.load(f)
            else:
                dados = {"transportadoras": {}, "origem_padrao": "BA"}
            
            dados['redespachos'] = redespachos
            
            with open(self.config_redespacho, 'w', encoding='utf-8') as f:
                json.dump(dados, f, indent=2, ensure_ascii=False)
            
            messagebox.showinfo("Sucesso", "Configuração de redespacho salva!")
            
        except Exception as e:
            messagebox.showerror("Erro", f"Erro ao salvar redespacho: {e}")
    
    def selecionar_pasta_saida(self):
        """Permite selecionar pasta de saída"""
        pasta = filedialog.askdirectory(title="Selecionar pasta para salvar os mapas")
        if pasta:
            self.pasta_saida = Path(pasta)
            self.pasta_label.config(text=f"Pasta: {self.pasta_saida}")
    
    def gerar_mapa(self, tipo):
        """Gera mapa SP ou BA"""
        try:
            self.salvar_tudo()
            self.salvar_redespacho()
            
            if tipo == "sp":
                script = "scripts/gerar_mapa_sp.py"
            else:
                script = "scripts/gerar_mapa_ba.py"
            
            # Configurar environment
            env = os.environ.copy()
            env['PYTHONIOENCODING'] = 'utf-8'
            env['PASTA_SAIDA'] = str(self.pasta_saida)
            env['PREFIXO_ARQUIVO'] = tipo
            
            result = subprocess.run(
                [sys.executable, script], 
                capture_output=True, 
                text=True,
                encoding='utf-8',
                env=env
            )
            
            if result.returncode == 0:
                messagebox.showinfo("Sucesso", f"Mapa {tipo.upper()} gerado com sucesso!\n{result.stdout}")
            else:
                messagebox.showerror("Erro", f"Erro ao gerar mapa:\n{result.stderr}")
                
        except Exception as e:
            messagebox.showerror("Erro", f"Erro ao executar: {e}")

def main():
    root = tk.Tk()
    app = EditorTransportadoras(root)
    root.mainloop()

if __name__ == "__main__":
    main()