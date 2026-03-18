import sqlite3
from datetime import datetime

class Database:
    def __init__(self, db_name="estoque.db"):
        self.db_name = db_name
        self.criar_tabelas()
    
    def conectar(self):
        return sqlite3.connect(self.db_name)
    
    def criar_tabelas(self):
        conn = self.conectar()
        cursor = conn.cursor()
        
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS produtos (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                codigo_barras TEXT UNIQUE,
                nome TEXT NOT NULL,
                categoria TEXT,
                quantidade REAL,
                unidade TEXT,
                data_validade DATE,
                data_cadastro DATE DEFAULT CURRENT_DATE
            )
        ''')
        
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS historico_compras (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                produto_id INTEGER,
                data_compra DATE,
                quantidade REAL,
                FOREIGN KEY (produto_id) REFERENCES produtos (id)
            )
        ''')
        
        conn.commit()
        conn.close()
    
    def adicionar_produto(self, produto):
        conn = self.conectar()
        cursor = conn.cursor()
        
        try:
            cursor.execute('''
                INSERT INTO produtos 
                (codigo_barras, nome, categoria, quantidade, unidade, data_validade)
                VALUES (?, ?, ?, ?, ?, ?)
            ''', (produto.codigo_barras, produto.nome, produto.categoria, 
                  produto.quantidade, produto.unidade, produto.data_validade))
            
            conn.commit()
            return cursor.lastrowid
        except sqlite3.IntegrityError:
            return None
        finally:
            conn.close()
    
    def listar_produtos(self):
        conn = self.conectar()
        cursor = conn.cursor()
        
        cursor.execute('''
            SELECT id, codigo_barras, nome, categoria, quantidade, 
                   unidade, data_validade 
            FROM produtos 
            ORDER BY nome
        ''')
        
        produtos = cursor.fetchall()
        conn.close()
        return produtos
    
    def atualizar_quantidade(self, produto_id, nova_quantidade):
        conn = self.conectar()
        cursor = conn.cursor()
        
        cursor.execute('''
            UPDATE produtos 
            SET quantidade = ? 
            WHERE id = ?
        ''', (nova_quantidade, produto_id))
        
        conn.commit()
        conn.close()
    
    def registrar_compra(self, produto_id, quantidade):
        conn = self.conectar()
        cursor = conn.cursor()
        
        cursor.execute('''
            INSERT INTO historico_compras (produto_id, data_compra, quantidade)
            VALUES (?, CURRENT_DATE, ?)
        ''', (produto_id, quantidade))
        
        conn.commit()
        conn.close()
    
    def buscar_produto_por_codigo(self, codigo_barras):
        conn = self.conectar()
        cursor = conn.cursor()
        
        cursor.execute('''
            SELECT id, nome, categoria, quantidade, unidade, data_validade
            FROM produtos 
            WHERE codigo_barras = ?
        ''', (codigo_barras,))
        
        produto = cursor.fetchone()
        conn.close()
        return produto
    
    def sugestao_compras(self):
        conn = self.conectar()
        cursor = conn.cursor()
        
        cursor.execute('''
            SELECT p.nome, p.categoria, p.quantidade, p.unidade,
                   COUNT(h.id) as frequencia
            FROM produtos p
            LEFT JOIN historico_compras h ON p.id = h.produto_id
            WHERE p.quantidade < 1
            GROUP BY p.id
            ORDER BY frequencia DESC, p.quantidade ASC
            LIMIT 10
        ''')
        
        sugestoes = cursor.fetchall()
        conn.close()
        return sugestoes