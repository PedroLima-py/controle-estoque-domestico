# Controle de Estoque Doméstico

Sistema simples para controlar itens de despensa, produtos de limpeza e outros itens domesticos. Nunca mais compre algo que já tem em casa.

## Funcionalidades

- Cadastro de produtos com nome, categoria, quantidade e validade
- Visualização em tabela com status de cada item
- Alertas de produtos vencendo ou acabando
- Sugestões de compra baseadas no histórico
- Scanner de código de barras usando a camera do celular

## Como usar

1. Instale as dependências:
pip install -r requirements.txt

2. Execute o programa:
python app.py

3. Para usar o scanner:
- Conecte seu celular como webcam ou use a camera do notebook
- Clique em "Scanner" no menu e aponte para o codigo de barras

## Estrutura

- app.py: Interface gráfica
- database.py: Operações com banco de dados
- models.py: Classes e regras de negócio
- utils.py: Funções auxiliares
- barcode_scanner.py: Leitura de codigos de barras

## Banco de Dados

O sistema usa SQLite e cria automaticamente o arquivo estoque.db com as tabelas:
- produtos: Informações dos itens
- historico_compras: Registro de compras para sugestões

## Contribuição

Sinta-se a vontade para sugerir melhorias ou relatar problemas.