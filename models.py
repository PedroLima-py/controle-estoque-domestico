from datetime import datetime, timedelta

class Produto:
    def __init__(self, nome, categoria, quantidade, unidade, 
                 data_validade=None, codigo_barras=None):
        self.nome = nome
        self.categoria = categoria
        self.quantidade = float(quantidade)
        self.unidade = unidade
        self.data_validade = data_validade
        self.codigo_barras = codigo_barras
    
    def status(self):
        hoje = datetime.now().date()
        
        if self.quantidade <= 0:
            return "acabou"
        
        if self.data_validade:
            try:
                data_validade = datetime.strptime(self.data_validade, "%Y-%m-%d").date()
                dias_para_vencer = (data_validade - hoje).days
                
                if dias_para_vencer < 0:
                    return "vencido"
                elif dias_para_vencer == 0:
                    return "vence hoje"
                elif dias_para_vencer <= 2:
                    return "vence amanha"
                elif dias_para_vencer <= 7:
                    return "vence em breve"
            except:
                pass
        
        if self.quantidade < 1:
            return "acabando"
        
        return "ok"
    
    def alerta(self):
        status_atual = self.status()
        alertas = {
            "vencido": f"{self.nome} esta vencido",
            "vence hoje": f"{self.nome} vence hoje",
            "vence amanha": f"{self.nome} vence amanha",
            "vence em breve": f"{self.nome} vence em breve",
            "acabando": f"{self.nome} esta acabando"
        }
        
        return alertas.get(status_atual, None)
    
    def para_tabela(self):
        status_atual = self.status()
        
        if status_atual == "vencido":
            status_display = "VENCIDO"
        elif status_atual == "vence hoje":
            status_display = "VENCE HOJE"
        elif status_atual == "vence amanha":
            status_display = "VENCE AMANHA"
        elif status_atual == "vence em breve":
            status_display = "VENCE EM BREVE"
        elif status_atual == "acabando":
            status_display = "ACABANDO"
        else:
            status_display = "OK"
        
        return status_display