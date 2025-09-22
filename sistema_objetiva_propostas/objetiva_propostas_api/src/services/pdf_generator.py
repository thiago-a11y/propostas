from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib.units import inch
from reportlab.lib.colors import HexColor
from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer, Table, TableStyle, PageBreak
from reportlab.lib.enums import TA_CENTER, TA_LEFT, TA_RIGHT, TA_JUSTIFY
from datetime import datetime
import json
import os

class PDFGenerator:
    def __init__(self):
        self.styles = getSampleStyleSheet()
        self.setup_custom_styles()
    
    def setup_custom_styles(self):
        """Configurar estilos customizados para o PDF"""
        # Estilo para título principal
        self.styles.add(ParagraphStyle(
            name='CustomTitle',
            parent=self.styles['Heading1'],
            fontSize=24,
            spaceAfter=30,
            alignment=TA_CENTER,
            textColor=HexColor('#1e40af')
        ))
        
        # Estilo para subtítulos
        self.styles.add(ParagraphStyle(
            name='CustomHeading',
            parent=self.styles['Heading2'],
            fontSize=16,
            spaceAfter=12,
            spaceBefore=20,
            textColor=HexColor('#1e40af')
        ))
        
        # Estilo para texto normal
        self.styles.add(ParagraphStyle(
            name='CustomNormal',
            parent=self.styles['Normal'],
            fontSize=11,
            spaceAfter=6,
            alignment=TA_JUSTIFY
        ))
        
        # Estilo para valores monetários
        self.styles.add(ParagraphStyle(
            name='MoneyStyle',
            parent=self.styles['Normal'],
            fontSize=12,
            alignment=TA_RIGHT,
            textColor=HexColor('#059669')
        ))
    
    def gerar_proposta_pdf(self, proposta, output_path):
        """Gerar PDF da proposta comercial"""
        doc = SimpleDocTemplate(
            output_path,
            pagesize=A4,
            rightMargin=72,
            leftMargin=72,
            topMargin=72,
            bottomMargin=18
        )
        
        story = []
        
        # Cabeçalho
        story.extend(self._criar_cabecalho(proposta))
        
        # Dados do cliente
        story.extend(self._criar_secao_cliente(proposta))
        
        # Licenças selecionadas
        if proposta.get_licencas():
            story.extend(self._criar_secao_licencas(proposta))
        
        # Serviços de implantação
        story.extend(self._criar_secao_servicos(proposta))
        
        # Escopo detalhado
        story.extend(self._criar_secao_escopo(proposta))
        
        # Resumo financeiro
        story.extend(self._criar_secao_financeira(proposta))
        
        # Condições gerais
        story.extend(self._criar_secao_condicoes())
        
        # Gerar o PDF
        doc.build(story)
        return output_path
    
    def _criar_cabecalho(self, proposta):
        """Criar cabeçalho da proposta"""
        elements = []
        
        # Título principal
        elements.append(Paragraph("PROPOSTA COMERCIAL", self.styles['CustomTitle']))
        elements.append(Spacer(1, 12))
        
        # Informações da proposta
        data_atual = datetime.now().strftime("%d/%m/%Y")
        ref_proposta = f"Ref.: {proposta.id:06d}_{datetime.now().strftime('%m%y')}"
        
        elements.append(Paragraph(f"<b>Data:</b> {data_atual}", self.styles['CustomNormal']))
        elements.append(Paragraph(f"<b>Referência:</b> {ref_proposta}", self.styles['CustomNormal']))
        elements.append(Spacer(1, 20))
        
        return elements
    
    def _criar_secao_cliente(self, proposta):
        """Criar seção com dados do cliente"""
        elements = []
        
        elements.append(Paragraph("DADOS DO CLIENTE", self.styles['CustomHeading']))
        
        # Tabela com dados do cliente
        data = [
            ['Empresa:', proposta.empresa],
            ['Canal de Vendas:', proposta.canal_vendas],
            ['Vendedor Responsável:', proposta.vendedor]
        ]
        
        table = Table(data, colWidths=[2*inch, 4*inch])
        table.setStyle(TableStyle([
            ('ALIGN', (0, 0), (-1, -1), 'LEFT'),
            ('FONTNAME', (0, 0), (0, -1), 'Helvetica-Bold'),
            ('FONTSIZE', (0, 0), (-1, -1), 11),
            ('BOTTOMPADDING', (0, 0), (-1, -1), 8),
        ]))
        
        elements.append(table)
        elements.append(Spacer(1, 20))
        
        return elements
    
    def _criar_secao_licencas(self, proposta):
        """Criar seção com licenças selecionadas"""
        elements = []
        licencas = proposta.get_licencas()
        
        if not any(lic.get('quantidade', 0) > 0 for lic in licencas.values()):
            return elements
        
        elements.append(Paragraph("LICENÇAS DE SOFTWARE", self.styles['CustomHeading']))
        
        # Nomes e modalidades das licenças
        nomes_licencas = {
            'diamond_indirect': ('Diamond Indirect', 'Usuário Nomeado'),
            'diamond_express': ('DiamondExpress', 'Usuário Nomeado'),
            'diamond_web': ('DiamondWeb', 'Usuário Nomeado'),
            'apontamento': ('Apontamento', 'Terminal'),
            'aps': ('APS', 'Usuário Nomeado'),
            'maintenance_one': ('MaintenanceOne', 'CNPJ'),
            'maintenance_web': ('MaintenanceWeb', 'Usuário Nomeado'),
            'pdm_connect': ('PDM Connect', 'Usuário Nomeado')
        }
        
        data = [['Licença', 'Modalidade', 'Quantidade']]
        
        for licenca_key, config in licencas.items():
            quantidade = config.get('quantidade', 0)
            if quantidade > 0:
                nome, modalidade = nomes_licencas.get(licenca_key, (licenca_key, 'N/A'))
                data.append([nome, modalidade, str(quantidade)])
        
        if len(data) > 1:  # Se há licenças além do cabeçalho
            table = Table(data, colWidths=[2.5*inch, 2*inch, 1*inch])
            table.setStyle(TableStyle([
                ('BACKGROUND', (0, 0), (-1, 0), HexColor('#f3f4f6')),
                ('TEXTCOLOR', (0, 0), (-1, 0), HexColor('#1f2937')),
                ('ALIGN', (0, 0), (-1, -1), 'LEFT'),
                ('ALIGN', (2, 0), (2, -1), 'CENTER'),
                ('FONTNAME', (0, 0), (-1, 0), 'Helvetica-Bold'),
                ('FONTSIZE', (0, 0), (-1, -1), 10),
                ('GRID', (0, 0), (-1, -1), 1, HexColor('#d1d5db')),
                ('VALIGN', (0, 0), (-1, -1), 'MIDDLE'),
                ('BOTTOMPADDING', (0, 0), (-1, -1), 8),
                ('TOPPADDING', (0, 0), (-1, -1), 8),
            ]))
            
            elements.append(table)
            elements.append(Spacer(1, 20))
        
        return elements
    
    def _criar_secao_servicos(self, proposta):
        """Criar seção com serviços de implantação"""
        elements = []
        servicos = proposta.get_servicos()
        
        elements.append(Paragraph("SERVIÇOS DE IMPLANTAÇÃO", self.styles['CustomHeading']))
        
        # Nomes dos serviços e valores
        nomes_servicos = {
            'diamondone_pcp_suprimento': 'DiamondOne (PCP/Suprimento)',
            'mrp': 'MRP',
            'orcamento': 'Orçamento',
            'diamond_express': 'Diamond Express',
            'apontamento': 'Apontamento',
            'databook': 'DataBook',
            'separacao_web': 'Separação Web',
            'acompanhamento_beneficiamento_web': 'Acompanhamento/Beneficiamento Web',
            'custos': 'Custos',
            'carrosel': 'Carrossel',
            'aps': 'APS',
            'maintenance_one': 'MaintenanceOne',
            'maintenance_web': 'MaintenanceWeb',
            'fundicao': 'Fundição',
            'plano_de_trabalho': 'Plano de Trabalho',
            'pdm_connect': 'PDM Connect',
            'desenvolvimento': 'Desenvolvimento',
            'acompanhamento_pos_golive': 'Acompanhamento Pós Go-live'
        }
        
        valores_servicos = {
            'diamondone_pcp_suprimento': 30000,
            'mrp': 15000,
            'orcamento': 15000,
            'diamond_express': 35000,
            'apontamento': 12000,
            'databook': 12000,
            'separacao_web': 8000,
            'acompanhamento_beneficiamento_web': 8000,
            'custos': 18000,
            'carrosel': 13000,
            'aps': 40000,
            'maintenance_one': 20000,
            'maintenance_web': 8000,
            'fundicao': 20000,
            'plano_de_trabalho': 16500,
            'pdm_connect': 35000,
            'acompanhamento_pos_golive': 8500
        }
        
        data = [['Serviço', 'Valor (R$)']]
        
        for servico_key, config in servicos.items():
            if config.get('selecionado', False):
                nome = nomes_servicos.get(servico_key, servico_key)
                
                if servico_key == 'desenvolvimento':
                    horas = config.get('quantidade_horas', 0)
                    valor = horas * 220
                    nome += f" ({horas} horas)"
                else:
                    valor = valores_servicos.get(servico_key, 0)
                
                valor_formatado = f"R$ {valor:,.2f}".replace(',', 'X').replace('.', ',').replace('X', '.')
                data.append([nome, valor_formatado])
        
        if len(data) > 1:  # Se há serviços além do cabeçalho
            table = Table(data, colWidths=[4*inch, 1.5*inch])
            table.setStyle(TableStyle([
                ('BACKGROUND', (0, 0), (-1, 0), HexColor('#f3f4f6')),
                ('TEXTCOLOR', (0, 0), (-1, 0), HexColor('#1f2937')),
                ('ALIGN', (0, 0), (0, -1), 'LEFT'),
                ('ALIGN', (1, 0), (1, -1), 'RIGHT'),
                ('FONTNAME', (0, 0), (-1, 0), 'Helvetica-Bold'),
                ('FONTSIZE', (0, 0), (-1, -1), 10),
                ('GRID', (0, 0), (-1, -1), 1, HexColor('#d1d5db')),
                ('VALIGN', (0, 0), (-1, -1), 'MIDDLE'),
                ('BOTTOMPADDING', (0, 0), (-1, -1), 8),
                ('TOPPADDING', (0, 0), (-1, -1), 8),
            ]))
            
            elements.append(table)
            elements.append(Spacer(1, 20))
        
        return elements
    
    def _criar_secao_escopo(self, proposta):
        """Criar seção com escopo detalhado dos serviços"""
        elements = []
        servicos = proposta.get_servicos()
        
        # Carregar escopos dos serviços
        escopos_path = os.path.join(os.path.dirname(__file__), '..', 'escopos_servicos.json')
        try:
            with open(escopos_path, 'r', encoding='utf-8') as f:
                escopos = json.load(f)
        except FileNotFoundError:
            return elements
        
        # Verificar se há serviços selecionados
        servicos_selecionados = [k for k, v in servicos.items() if v.get('selecionado', False)]
        if not servicos_selecionados:
            return elements
        
        elements.append(PageBreak())
        elements.append(Paragraph("ESCOPO DETALHADO DOS SERVIÇOS", self.styles['CustomHeading']))
        elements.append(Spacer(1, 12))
        
        for servico_key in servicos_selecionados:
            # Mapear chaves de serviços para chaves de escopo
            mapeamento_escopo = {
                'diamondone_pcp_suprimento': 'diamondone_pcp_suprimento',
                'mrp': 'mrp',
                'orcamento': 'orcamento',
                'diamond_express': 'diamond_express',
                'apontamento': 'apontamento',
                'databook': 'apontamento_qualidade_databook',
                'separacao_web': 'separacao_web',
                'acompanhamento_beneficiamento_web': 'acompanhamento_beneficiamento_web',
                'custos': 'custos',
                'carrosel': 'carrosel',
                'aps': 'aps',
                'maintenance_one': 'maintenance_one_web',
                'maintenance_web': 'maintenance_one_web',
                'fundicao': 'fundicao',
                'plano_de_trabalho': 'plano_de_trabalho',
                'pdm_connect': 'pdm_connect'
            }
            
            escopo_key = mapeamento_escopo.get(servico_key)
            if escopo_key and escopo_key in escopos:
                escopo_info = escopos[escopo_key]
                nome_servico = escopo_info['name']
                escopo_texto = escopo_info['scope']
                
                # Título do serviço
                elements.append(Paragraph(f"<b>{nome_servico}</b>", self.styles['Heading3']))
                elements.append(Spacer(1, 6))
                
                # Texto do escopo
                # Dividir por quebras de linha e criar parágrafos
                paragrafos = escopo_texto.split('\n\n')
                for paragrafo in paragrafos:
                    if paragrafo.strip():
                        elements.append(Paragraph(paragrafo.strip(), self.styles['CustomNormal']))
                
                elements.append(Spacer(1, 15))
        
        return elements
    
    def _criar_secao_financeira(self, proposta):
        """Criar seção com resumo financeiro"""
        elements = []
        
        elements.append(Paragraph("RESUMO FINANCEIRO", self.styles['CustomHeading']))
        
        # Formatação de valores
        subtotal_fmt = f"R$ {proposta.subtotal:,.2f}".replace(',', 'X').replace('.', ',').replace('X', '.')
        gerenciamento_fmt = f"R$ {proposta.gerenciamento:,.2f}".replace(',', 'X').replace('.', ',').replace('X', '.')
        total_fmt = f"R$ {proposta.total:,.2f}".replace(',', 'X').replace('.', ',').replace('X', '.')
        parcela_fmt = f"R$ {proposta.valor_parcela:,.2f}".replace(',', 'X').replace('.', ',').replace('X', '.')
        
        data = [
            ['Subtotal dos Serviços:', subtotal_fmt],
            ['Gerenciamento (10%):', gerenciamento_fmt],
            ['', ''],  # Linha em branco
            ['TOTAL GERAL:', total_fmt],
            ['', ''],  # Linha em branco
            [f'Valor da Parcela ({proposta.condicao_pagamento}):', parcela_fmt]
        ]
        
        table = Table(data, colWidths=[3*inch, 2*inch])
        table.setStyle(TableStyle([
            ('ALIGN', (0, 0), (0, -1), 'LEFT'),
            ('ALIGN', (1, 0), (1, -1), 'RIGHT'),
            ('FONTNAME', (0, 3), (1, 3), 'Helvetica-Bold'),
            ('FONTSIZE', (0, 3), (1, 3), 14),
            ('TEXTCOLOR', (0, 3), (1, 3), HexColor('#059669')),
            ('LINEBELOW', (0, 2), (1, 2), 1, HexColor('#000000')),
            ('FONTSIZE', (0, 0), (-1, -1), 11),
            ('BOTTOMPADDING', (0, 0), (-1, -1), 6),
        ]))
        
        elements.append(table)
        elements.append(Spacer(1, 20))
        
        return elements
    
    def _criar_secao_condicoes(self):
        """Criar seção com condições gerais"""
        elements = []
        
        elements.append(Paragraph("CONDIÇÕES GERAIS", self.styles['CustomHeading']))
        
        condicoes = [
            "Esta proposta tem validade de 15 dias, contados a partir de sua emissão.",
            "Os valores apresentados são válidos para as condições e quantidades especificadas.",
            "O projeto será executado conforme cronograma a ser definido em conjunto com o cliente.",
            "Eventuais customizações não previstas nesta proposta serão orçadas separadamente.",
            "A Objetiva Solução se compromete a fornecer suporte técnico durante todo o período de implantação."
        ]
        
        for condicao in condicoes:
            elements.append(Paragraph(f"• {condicao}", self.styles['CustomNormal']))
        
        elements.append(Spacer(1, 30))
        
        # Assinatura
        elements.append(Paragraph("Atenciosamente,", self.styles['CustomNormal']))
        elements.append(Spacer(1, 40))
        elements.append(Paragraph("<b>Equipe Comercial</b>", self.styles['CustomNormal']))
        elements.append(Paragraph("Objetiva Solução", self.styles['CustomNormal']))
        
        return elements
