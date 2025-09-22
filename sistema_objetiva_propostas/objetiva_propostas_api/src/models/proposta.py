from flask_sqlalchemy import SQLAlchemy
from datetime import datetime
import json

db = SQLAlchemy()

class Proposta(db.Model):
    __tablename__ = 'propostas'
    
    id = db.Column(db.Integer, primary_key=True)
    
    # Dados do cliente
    empresa = db.Column(db.String(200), nullable=False)
    canal_vendas = db.Column(db.String(100), nullable=False)
    vendedor = db.Column(db.String(100), nullable=False)
    
    # Licenças (armazenadas como JSON)
    licencas = db.Column(db.Text, nullable=True)
    
    # Serviços selecionados (armazenados como JSON)
    servicos = db.Column(db.Text, nullable=False)
    
    # Valores calculados
    subtotal = db.Column(db.Float, nullable=False, default=0.0)
    gerenciamento = db.Column(db.Float, nullable=False, default=0.0)
    total = db.Column(db.Float, nullable=False, default=0.0)
    
    # Condições de pagamento
    condicao_pagamento = db.Column(db.String(10), nullable=False)  # 3x, 4x, 5x, 6x
    valor_parcela = db.Column(db.Float, nullable=False, default=0.0)
    
    # Metadados
    data_criacao = db.Column(db.DateTime, default=datetime.utcnow)
    data_atualizacao = db.Column(db.DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    
    # Status da proposta
    status = db.Column(db.String(20), default='rascunho')  # rascunho, finalizada, enviada
    
    # ID da sincronização com HubSpot (opcional)
    hubspot_deal_id = db.Column(db.String(50), nullable=True)
    
    def __init__(self, empresa, canal_vendas, vendedor, servicos, condicao_pagamento, licencas=None):
        self.empresa = empresa
        self.canal_vendas = canal_vendas
        self.vendedor = vendedor
        self.licencas = json.dumps(licencas) if licencas else None
        self.servicos = json.dumps(servicos)
        self.condicao_pagamento = condicao_pagamento
        self._calcular_valores()
    
    def _calcular_valores(self):
        """Calcula os valores da proposta baseado nos serviços selecionados"""
        servicos_data = json.loads(self.servicos) if isinstance(self.servicos, str) else self.servicos
        
        subtotal = 0.0
        
        # Valores fixos dos serviços
        valores_servicos = {
            'diamondone_pcp_suprimento': 30000.00,
            'mrp': 15000.00,
            'orcamento': 15000.00,
            'diamond_express': 35000.00,
            'apontamento': 12000.00,
            'databook': 12000.00,
            'separacao_web': 8000.00,
            'acompanhamento_beneficiamento_web': 8000.00,
            'custos': 18000.00,
            'carrosel': 13000.00,
            'aps': 40000.00,
            'maintenance_one': 20000.00,
            'maintenance_web': 8000.00,
            'fundicao': 20000.00,
            'plano_de_trabalho': 16500.00,
            'pdm_connect': 35000.00,
            'acompanhamento_pos_golive': 8500.00
        }
        
        # Somar serviços selecionados
        for servico, config in servicos_data.items():
            if config.get('selecionado', False):
                if servico == 'desenvolvimento':
                    # Desenvolvimento é calculado por horas
                    horas = config.get('quantidade_horas', 0)
                    subtotal += horas * 220.00
                else:
                    # Outros serviços têm valor fixo
                    subtotal += valores_servicos.get(servico, 0.0)
        
        self.subtotal = subtotal
        self.gerenciamento = subtotal * 0.10  # 10% do subtotal
        self.total = subtotal + self.gerenciamento
        
        # Calcular valor da parcela
        num_parcelas = int(self.condicao_pagamento.replace('x', ''))
        self.valor_parcela = self.total / num_parcelas
    
    def get_licencas(self):
        """Retorna as licenças como dicionário Python"""
        return json.loads(self.licencas) if self.licencas else {}
    
    def get_servicos(self):
        """Retorna os serviços como dicionário Python"""
        return json.loads(self.servicos)
    
    def set_licencas(self, licencas):
        """Define as licenças a partir de um dicionário Python"""
        self.licencas = json.dumps(licencas)
    
    def set_servicos(self, servicos):
        """Define os serviços a partir de um dicionário Python"""
        self.servicos = json.dumps(servicos)
        self._calcular_valores()
    
    def to_dict(self):
        """Converte a proposta para dicionário para serialização JSON"""
        return {
            'id': self.id,
            'empresa': self.empresa,
            'canal_vendas': self.canal_vendas,
            'vendedor': self.vendedor,
            'licencas': self.get_licencas(),
            'servicos': self.get_servicos(),
            'subtotal': self.subtotal,
            'gerenciamento': self.gerenciamento,
            'total': self.total,
            'condicao_pagamento': self.condicao_pagamento,
            'valor_parcela': self.valor_parcela,
            'data_criacao': self.data_criacao.isoformat() if self.data_criacao else None,
            'data_atualizacao': self.data_atualizacao.isoformat() if self.data_atualizacao else None,
            'status': self.status,
            'hubspot_deal_id': self.hubspot_deal_id
        }
    
    def __repr__(self):
        return f'<Proposta {self.id}: {self.empresa} - R$ {self.total:.2f}>'
