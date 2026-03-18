import tkinter as tk
from tkinter import ttk, messagebox
from datetime import datetime
from database import Database
from models import Produto
from utils import formatar_data_br, validar_data, validar_quantidade
from barcode_scanner import BarcodeScanner

class ControleEstoqueApp:
    def __init__(self, root):
        self.root = root
        self.root.title("Controle de Estoque Domestico")
        self.root.geometry("1000x600")
        
        self.db = Database()
        self.produto_atual = None
        
        self.criar_menu()
        self.criar_aba_produtos()
        self.criar_aba_alertas()
        self.criar_aba_sugestoes()
        
        self.atualizar_lista_produtos()
        self.atualizar_alertas()
    
    def criar_menu(self):
        menubar = tk.Menu(self.root)
        self.root.config(menu=menubar)
        
        arquivo_menu = tk.Menu(menubar, tearoff=0)
        menubar.add_cascade(label="Arquivo", menu=arquivo_menu)
        arquivo_menu.add_command(label="Adicionar Produto", command=self.abrir_form_produto)
        arquivo_menu.add_separator()
        arquivo_menu.add_command(label="Sair", command=self.root.quit)
        
        scanner_menu = tk.Menu(menubar, tearoff=0)
        menubar.add_cascade(label="Scanner", menu=scanner_menu)
        scanner_menu.add_command(label="Escanear Codigo", command=self.iniciar_scanner)
    
    def criar_aba_produtos(self):
        self.notebook = ttk.Notebook(self.root)
        self.notebook.pack(fill='both', expand=True, padx=10, pady=5)
        
        self.frame_produtos = ttk.Frame(self.notebook)
        self.notebook.add(self.frame_produtos, text="Produtos")
        
        frame_botoes = ttk.Frame(self.frame_produtos)
        frame_botoes.pack(fill='x', pady=5)
        
        btn_adicionar = ttk.Button(frame_botoes, text="Adicionar Produto", 
                                    command=self.abrir_form_produto)
        btn_adicionar.pack(side='left', padx=5)
        
        btn_editar = ttk.Button(frame_botoes, text="Editar Quantidade", 
                                 command=self.editar_quantidade)
        btn_editar.pack(side='left', padx=5)
        
        btn_atualizar = ttk.Button(frame_botoes, text="Atualizar Lista", 
                                    command=self.atualizar_lista_produtos)
        btn_atualizar.pack(side='left', padx=5)
        
        colunas = ('ID', 'Produto', 'Categoria', 'Quantidade', 
                   'Unidade', 'Validade', 'Status')
        
        self.tree_produtos = ttk.Treeview(self.frame_produtos, columns=colunas, 
                                          show='headings', height=20)
        
        for col in colunas:
            self.tree_produtos.heading(col, text=col)
            self.tree_produtos.column(col, width=100)
        
        self.tree_produtos.column('ID', width=50)
        self.tree_produtos.column('Produto', width=200)
        
        scrollbar = ttk.Scrollbar(self.frame_produtos, orient='vertical', 
                                   command=self.tree_produtos.yview)
        self.tree_produtos.configure(yscrollcommand=scrollbar.set)
        
        self.tree_produtos.pack(side='left', fill='both', expand=True)
        scrollbar.pack(side='right', fill='y')
    
    def criar_aba_alertas(self):
        self.frame_alertas = ttk.Frame(self.notebook)
        self.notebook.add(self.frame_alertas, text="Alertas")
        
        self.lista_alertas = tk.Listbox(self.frame_alertas, height=20, font=('Arial', 11))
        self.lista_alertas.pack(fill='both', expand=True, padx=10, pady=10)
    
    def criar_aba_sugestoes(self):
        self.frame_sugestoes = ttk.Frame(self.notebook)
        self.notebook.add(self.frame_sugestoes, text="Sugestoes de Compra")
        
        self.lista_sugestoes = tk.Listbox(self.frame_sugestoes, height=20, font=('Arial', 11))
        self.lista_sugestoes.pack(fill='both', expand=True, padx=10, pady=10)
    
    def abrir_form_produto(self, codigo_barras=None):
        form = tk.Toplevel(self.root)
        form.title("Adicionar Produto")
        form.geometry("500x400")
        
        campos = [
            ("Nome do Produto:", "entry_nome"),
            ("Categoria:", "entry_categoria"),
            ("Quantidade:", "entry_quantidade"),
            ("Unidade (kg, L, un):", "entry_unidade"),
            ("Data de Validade (AAAA-MM-DD):", "entry_validade"),
            ("Codigo de Barras:", "entry_codigo")
        ]
        
        entries = {}
        
        for i, (label_text, entry_name) in enumerate(campos):
            ttk.Label(form, text=label_text).grid(row=i, column=0, padx=5, pady=5, sticky='e')
            
            entry = ttk.Entry(form, width=30)
            entry.grid(row=i, column=1, padx=5, pady=5)
            entries[entry_name] = entry
        
        if codigo_barras:
            entries['entry_codigo'].insert(0, codigo_barras)
        
        entries['entry_quantidade'].insert(0, "1")
        entries['entry_unidade'].insert(0, "un")
        
        btn_salvar = ttk.Button(form, text="Salvar", 
                                 command=lambda: self.salvar_produto(form, entries))
        btn_salvar.grid(row=len(campos), column=0, columnspan=2, pady=20)
    
    def salvar_produto(self, form, entries):
        nome = entries['entry_nome'].get()
        categoria = entries['entry_categoria'].get()
        quantidade = entries['entry_quantidade'].get()
        unidade = entries['entry_unidade'].get()
        validade = entries['entry_validade'].get()
        codigo = entries['entry_codigo'].get()
        
        if not nome:
            messagebox.showerror("Erro", "Nome do produto e obrigatorio")
            return
        
        if not validar_quantidade(quantidade):
            messagebox.showerror("Erro", "Quantidade invalida")
            return
        
        if validade and not validar_data(validade):
            messagebox.showerror("Erro", "Formato de data invalido. Use AAAA-MM-DD")
            return
        
        if not unidade:
            unidade = "un"
        
        produto = Produto(
            nome=nome,
            categoria=categoria if categoria else "Outros",
            quantidade=float(quantidade),
            unidade=unidade,
            data_validade=validade if validade else None,
            codigo_barras=codigo if codigo else None
        )
        
        self.db.adicionar_produto(produto)
        self.atualizar_lista_produtos()
        self.atualizar_alertas()
        
        form.destroy()
        messagebox.showinfo("Sucesso", "Produto adicionado com sucesso")
    
    def editar_quantidade(self):
        selecionado = self.tree_produtos.selection()
        if not selecionado:
            messagebox.showwarning("Aviso", "Selecione um produto")
            return
        
        item = self.tree_produtos.item(selecionado[0])
        produto_id = item['values'][0]
        nome = item['values'][1]
        quantidade_atual = float(item['values'][3])
        
        form = tk.Toplevel(self.root)
        form.title("Editar Quantidade")
        form.geometry("300x150")
        
        ttk.Label(form, text=f"Produto: {nome}").pack(pady=10)
        ttk.Label(form, text=f"Quantidade atual: {quantidade_atual}").pack()
        
        ttk.Label(form, text="Nova quantidade:").pack(pady=5)
        entry_nova_qtd = ttk.Entry(form)
        entry_nova_qtd.pack()
        
        def salvar():
            try:
                nova_qtd = float(entry_nova_qtd.get())
                if nova_qtd >= 0:
                    self.db.atualizar_quantidade(produto_id, nova_qtd)
                    
                    if nova_qtd > quantidade_atual:
                        self.db.registrar_compra(produto_id, nova_qtd - quantidade_atual)
                    
                    self.atualizar_lista_produtos()
                    self.atualizar_alertas()
                    form.destroy()
                    messagebox.showinfo("Sucesso", "Quantidade atualizada")
                else:
                    messagebox.showerror("Erro", "Quantidade deve ser maior ou igual a zero")
            except ValueError:
                messagebox.showerror("Erro", "Digite um numero valido")
        
        ttk.Button(form, text="Salvar", command=salvar).pack(pady=10)
    
    def atualizar_lista_produtos(self):
        for item in self.tree_produtos.get_children():
            self.tree_produtos.delete(item)
        
        produtos = self.db.listar_produtos()
        
        for produto in produtos:
            produto_obj = Produto(
                nome=produto[2],
                categoria=produto[3],
                quantidade=produto[4],
                unidade=produto[5],
                data_validade=produto[6]
            )
            
            status = produto_obj.para_tabela()
            validade_formatada = formatar_data_br(produto[6])
            
            self.tree_produtos.insert('', 'end', values=(
                produto[0],
                produto[2],
                produto[3],
                f"{produto[4]}",
                produto[5],
                validade_formatada,
                status
            ))
    
    def atualizar_alertas(self):
        self.lista_alertas.delete(0, tk.END)
        
        produtos = self.db.listar_produtos()
        alertas_encontrados = False
        
        for produto in produtos:
            produto_obj = Produto(
                nome=produto[2],
                categoria=produto[3],
                quantidade=produto[4],
                unidade=produto[5],
                data_validade=produto[6]
            )
            
            alerta = produto_obj.alerta()
            if alerta:
                self.lista_alertas.insert(tk.END, f"• {alerta}")
                alertas_encontrados = True
        
        if not alertas_encontrados:
            self.lista_alertas.insert(tk.END, "Nenhum alerta no momento")
        
        self.atualizar_sugestoes()
    
    def atualizar_sugestoes(self):
        self.lista_sugestoes.delete(0, tk.END)
        
        sugestoes = self.db.sugestao_compras()
        
        if sugestoes:
            self.lista_sugestoes.insert(tk.END, "SUGESTOES BASEADAS NO SEU HISTORICO:")
            self.lista_sugestoes.insert(tk.END, "")
            
            for sugestao in sugestoes:
                nome, categoria, quantidade, unidade, frequencia = sugestao
                self.lista_sugestoes.insert(
                    tk.END, 
                    f"• {nome} ({categoria}) - Estoque: {quantidade} {unidade}"
                )
        else:
            self.lista_sugestoes.insert(tk.END, "Nenhuma sugestao disponivel")
            self.lista_sugestoes.insert(tk.END, "")
            self.lista_sugestoes.insert(tk.END, "Compre mais produtos para gerar sugestoes personalizadas")
    
    def iniciar_scanner(self):
        scanner = BarcodeScanner(self.codigo_encontrado)
        scanner.iniciar()
    
    def codigo_encontrado(self, codigo):
        produto = self.db.buscar_produto_por_codigo(codigo)
        
        if produto:
            resposta = messagebox.askyesno(
                "Produto Encontrado",
                f"Produto: {produto[1]}\n"
                f"Categoria: {produto[2]}\n"
                f"Quantidade atual: {produto[3]} {produto[4]}\n\n"
                "Deseja adicionar mais unidades?"
            )
            
            if resposta:
                self.editar_quantidade_existente(produto[0])
        else:
            resposta = messagebox.askyesno(
                "Produto Novo",
                f"Codigo {codigo} nao encontrado.\n\n"
                "Deseja cadastrar um novo produto com este codigo?"
            )
            
            if resposta:
                self.abrir_form_produto(codigo)
    
    def editar_quantidade_existente(self, produto_id):
        produtos = self.db.listar_produtos()
        for p in produtos:
            if p[0] == produto_id:
                nome = p[2]
                qtd_atual = p[4]
                
                form = tk.Toplevel(self.root)
                form.title("Adicionar Unidades")
                form.geometry("300x150")
                
                ttk.Label(form, text=f"Produto: {nome}").pack(pady=10)
                ttk.Label(form, text=f"Quantidade atual: {qtd_atual}").pack()
                
                ttk.Label(form, text="Quantidade a adicionar:").pack(pady=5)
                entry_adicionar = ttk.Entry(form)
                entry_adicionar.pack()
                
                def salvar():
                    try:
                        adicionar = float(entry_adicionar.get())
                        if adicionar > 0:
                            nova_qtd = qtd_atual + adicionar
                            self.db.atualizar_quantidade(produto_id, nova_qtd)
                            self.db.registrar_compra(produto_id, adicionar)
                            self.atualizar_lista_produtos()
                            self.atualizar_alertas()
                            form.destroy()
                            messagebox.showinfo("Sucesso", "Quantidade atualizada")
                    except ValueError:
                        messagebox.showerror("Erro", "Digite um numero valido")
                
                ttk.Button(form, text="Salvar", command=salvar).pack(pady=10)
                break

if __name__ == "__main__":
    root = tk.Tk()
    app = ControleEstoqueApp(root)
    root.mainloop()