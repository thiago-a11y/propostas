#!/usr/bin/env python3
"""
Script de teste para validar a geração de PDF das propostas
"""

import sys
import os
import json
from datetime import datetime

# Adicionar o diretório src ao path
sys.path.insert(0, os.path.join(os.path.dirname(__file__), 'src'))

from services.pdf_generator import PDFGenerator

class MockProposta:
    """Classe mock para simular uma proposta"""
    
    def __init__(self):
        self.id = 1
        self.empresa = "Empresa Teste Ltda"
        self.canal_vendas = "Direto"
        self.vendedor = "João Silva"
        self.condicao_pagamento = "4x"
        self.subtotal = 45000.00
        self.gerenciamento = 4500.00
        self.total = 49500.00
        self.valor_parcela = 12375.00
        self.data_criacao = datetime.now()
        
        # Serviços selecionados
        self._servicos = {
            'diamondone_pcp_suprimento': {'selecionado': True},
            'mrp': {'selecionado': True}
        }
        
        # Licenças selecionadas
        self._licencas = {
            'diamond_indirect': {'quantidade': 5},
            'apontamento': {'quantidade': 2}
        }
    
    def get_servicos(self):
        return self._servicos
    
    def get_licencas(self):
        return self._licencas
    
    def to_dict(self):
        return {
            'id': self.id,
            'empresa': self.empresa,
            'canal_vendas': self.canal_vendas,
            'vendedor': self.vendedor,
            'condicao_pagamento': self.condicao_pagamento,
            'subtotal': self.subtotal,
            'gerenciamento': self.gerenciamento,
            'total': self.total,
            'valor_parcela': self.valor_parcela,
            'servicos': self._servicos,
            'licencas': self._licencas
        }

def main():
    """Função principal de teste"""
    print("=== Teste de Geração de PDF ===")
    
    try:
        # Criar proposta mock
        proposta = MockProposta()
        print(f"✓ Proposta mock criada: {proposta.empresa}")
        
        # Criar gerador de PDF
        pdf_generator = PDFGenerator()
        print("✓ Gerador de PDF inicializado")
        
        # Definir caminho de saída
        output_path = os.path.join(os.path.dirname(__file__), 'proposta_teste.pdf')
        
        # Gerar PDF
        pdf_path = pdf_generator.gerar_proposta_pdf(proposta, output_path)
        print(f"✓ PDF gerado com sucesso: {pdf_path}")
        
        # Verificar se o arquivo foi criado
        if os.path.exists(pdf_path):
            file_size = os.path.getsize(pdf_path)
            print(f"✓ Arquivo PDF criado com {file_size} bytes")
            
            # Mostrar dados da proposta
            print("\n=== Dados da Proposta ===")
            print(f"Empresa: {proposta.empresa}")
            print(f"Vendedor: {proposta.vendedor}")
            print(f"Canal: {proposta.canal_vendas}")
            print(f"Condição: {proposta.condicao_pagamento}")
            print(f"Total: R$ {proposta.total:,.2f}")
            
            print("\n=== Serviços Selecionados ===")
            for servico, config in proposta.get_servicos().items():
                if config.get('selecionado'):
                    print(f"- {servico}")
            
            print("\n=== Licenças Selecionadas ===")
            for licenca, config in proposta.get_licencas().items():
                quantidade = config.get('quantidade', 0)
                if quantidade > 0:
                    print(f"- {licenca}: {quantidade}")
            
            print(f"\n✅ Teste concluído com sucesso!")
            print(f"📄 PDF disponível em: {pdf_path}")
            
        else:
            print("❌ Erro: Arquivo PDF não foi criado")
            return False
            
    except Exception as e:
        print(f"❌ Erro durante o teste: {str(e)}")
        import traceback
        traceback.print_exc()
        return False
    
    return True

if __name__ == "__main__":
    success = main()
    sys.exit(0 if success else 1)
