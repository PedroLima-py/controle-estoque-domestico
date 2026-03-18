import re
from datetime import datetime

def validar_data(data):
    if not data:
        return True
    
    try:
        datetime.strptime(data, "%Y-%m-%d")
        return True
    except ValueError:
        return False

def formatar_data_br(data):
    if not data:
        return "-"
    
    try:
        data_obj = datetime.strptime(data, "%Y-%m-%d")
        return data_obj.strftime("%d/%m/%Y")
    except:
        return data

def validar_quantidade(valor):
    try:
        qtd = float(valor)
        return qtd >= 0
    except ValueError:
        return False

def extrair_codigo_barras(texto):
    numeros = re.sub(r'\D', '', texto)
    if len(numeros) in [8, 12, 13, 14]:
        return numeros
    return None