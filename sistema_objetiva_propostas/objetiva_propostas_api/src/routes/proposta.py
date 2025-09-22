from flask import Blueprint, request, jsonify, send_file
from src.models.proposta import Proposta, db
from src.services.pdf_generator import PDFGenerator
import json
import os
import tempfile

proposta_bp = Blueprint('proposta', __name__)

@proposta_bp.route('/propostas', methods=['POST'])
def criar_proposta():
    """Criar uma nova proposta"""
    try:
        data = request.get_json()
        
        # Validar dados obrigatórios
        required_fields = ['empresa', 'canal_vendas', 'vendedor', 'servicos', 'condicao_pagamento']
        for field in required_fields:
            if field not in data:
                return jsonify({'erro': f'Campo obrigatório ausente: {field}'}), 400
        
        # Validar condição de pagamento
        if data['condicao_pagamento'] not in ['3x', '4x', '5x', '6x']:
            return jsonify({'erro': 'Condição de pagamento deve ser 3x, 4x, 5x ou 6x'}), 400
        
        # Criar nova proposta
        proposta = Proposta(
            empresa=data['empresa'],
            canal_vendas=data['canal_vendas'],
            vendedor=data['vendedor'],
            servicos=data['servicos'],
            condicao_pagamento=data['condicao_pagamento'],
            licencas=data.get('licencas')
        )
        
        db.session.add(proposta)
        db.session.commit()
        
        return jsonify({
            'mensagem': 'Proposta criada com sucesso',
            'proposta': proposta.to_dict()
        }), 201
        
    except Exception as e:
        db.session.rollback()
        return jsonify({'erro': f'Erro interno do servidor: {str(e)}'}), 500

@proposta_bp.route('/propostas/<int:proposta_id>', methods=['GET'])
def obter_proposta(proposta_id):
    """Obter uma proposta específica"""
    try:
        proposta = Proposta.query.get(proposta_id)
        
        if not proposta:
            return jsonify({'erro': 'Proposta não encontrada'}), 404
        
        return jsonify(proposta.to_dict()), 200
        
    except Exception as e:
        return jsonify({'erro': f'Erro interno do servidor: {str(e)}'}), 500

@proposta_bp.route('/propostas/<int:proposta_id>', methods=['PUT'])
def atualizar_proposta(proposta_id):
    """Atualizar uma proposta existente"""
    try:
        proposta = Proposta.query.get(proposta_id)
        
        if not proposta:
            return jsonify({'erro': 'Proposta não encontrada'}), 404
        
        data = request.get_json()
        
        # Atualizar campos se fornecidos
        if 'empresa' in data:
            proposta.empresa = data['empresa']
        if 'canal_vendas' in data:
            proposta.canal_vendas = data['canal_vendas']
        if 'vendedor' in data:
            proposta.vendedor = data['vendedor']
        if 'licencas' in data:
            proposta.set_licencas(data['licencas'])
        if 'servicos' in data:
            proposta.set_servicos(data['servicos'])
        if 'condicao_pagamento' in data:
            if data['condicao_pagamento'] not in ['3x', '4x', '5x', '6x']:
                return jsonify({'erro': 'Condição de pagamento deve ser 3x, 4x, 5x ou 6x'}), 400
            proposta.condicao_pagamento = data['condicao_pagamento']
            proposta._calcular_valores()  # Recalcular valores
        if 'status' in data:
            proposta.status = data['status']
        
        db.session.commit()
        
        return jsonify({
            'mensagem': 'Proposta atualizada com sucesso',
            'proposta': proposta.to_dict()
        }), 200
        
    except Exception as e:
        db.session.rollback()
        return jsonify({'erro': f'Erro interno do servidor: {str(e)}'}), 500

@proposta_bp.route('/propostas', methods=['GET'])
def listar_propostas():
    """Listar todas as propostas"""
    try:
        # Parâmetros de paginação
        page = request.args.get('page', 1, type=int)
        per_page = request.args.get('per_page', 10, type=int)
        
        # Filtros opcionais
        empresa = request.args.get('empresa')
        vendedor = request.args.get('vendedor')
        status = request.args.get('status')
        
        query = Proposta.query
        
        if empresa:
            query = query.filter(Proposta.empresa.ilike(f'%{empresa}%'))
        if vendedor:
            query = query.filter(Proposta.vendedor.ilike(f'%{vendedor}%'))
        if status:
            query = query.filter(Proposta.status == status)
        
        # Ordenar por data de criação (mais recentes primeiro)
        query = query.order_by(Proposta.data_criacao.desc())
        
        # Paginação
        propostas_paginadas = query.paginate(
            page=page, 
            per_page=per_page, 
            error_out=False
        )
        
        return jsonify({
            'propostas': [proposta.to_dict() for proposta in propostas_paginadas.items],
            'total': propostas_paginadas.total,
            'pages': propostas_paginadas.pages,
            'current_page': page,
            'per_page': per_page
        }), 200
        
    except Exception as e:
        return jsonify({'erro': f'Erro interno do servidor: {str(e)}'}), 500

@proposta_bp.route('/propostas/<int:proposta_id>', methods=['DELETE'])
def deletar_proposta(proposta_id):
    """Deletar uma proposta"""
    try:
        proposta = Proposta.query.get(proposta_id)
        
        if not proposta:
            return jsonify({'erro': 'Proposta não encontrada'}), 404
        
        db.session.delete(proposta)
        db.session.commit()
        
        return jsonify({'mensagem': 'Proposta deletada com sucesso'}), 200
        
    except Exception as e:
        db.session.rollback()
        return jsonify({'erro': f'Erro interno do servidor: {str(e)}'}), 500

@proposta_bp.route('/servicos', methods=['GET'])
def listar_servicos():
    """Listar todos os serviços disponíveis com seus valores"""
    servicos = {
        'diamondone_pcp_suprimento': {
            'nome': 'DiamondOne (PCP/Suprimento)',
            'valor': 30000.00
        },
        'mrp': {
            'nome': 'MRP',
            'valor': 15000.00
        },
        'orcamento': {
            'nome': 'Orçamento',
            'valor': 15000.00
        },
        'diamond_express': {
            'nome': 'Diamond Express',
            'valor': 35000.00
        },
        'apontamento': {
            'nome': 'Apontamento',
            'valor': 12000.00
        },
        'databook': {
            'nome': 'DataBook',
            'valor': 12000.00
        },
        'separacao_web': {
            'nome': 'Separação Web',
            'valor': 8000.00
        },
        'acompanhamento_beneficiamento_web': {
            'nome': 'Acompanhamento/Beneficiamento Web',
            'valor': 8000.00
        },
        'custos': {
            'nome': 'Custos',
            'valor': 18000.00
        },
        'carrosel': {
            'nome': 'Carrossel',
            'valor': 13000.00
        },
        'aps': {
            'nome': 'APS',
            'valor': 40000.00
        },
        'maintenance_one': {
            'nome': 'MaintenanceOne',
            'valor': 20000.00
        },
        'maintenance_web': {
            'nome': 'MaintenanceWeb',
            'valor': 8000.00
        },
        'fundicao': {
            'nome': 'Fundição',
            'valor': 20000.00
        },
        'plano_de_trabalho': {
            'nome': 'Plano de Trabalho',
            'valor': 16500.00
        },
        'pdm_connect': {
            'nome': 'PDM Connect',
            'valor': 35000.00
        },
        'desenvolvimento': {
            'nome': 'Desenvolvimento',
            'valor_hora': 220.00,
            'tipo': 'por_hora'
        },
        'acompanhamento_pos_golive': {
            'nome': 'Acompanhamento Pós Go-live',
            'valor': 8500.00
        }
    }
    
    return jsonify(servicos), 200

@proposta_bp.route('/licencas', methods=['GET'])
def listar_licencas():
    """Listar todos os tipos de licença disponíveis"""
    licencas = {
        'diamond_indirect': {
            'nome': 'Diamond Indirect',
            'modalidade': 'usuario_nomeado'
        },
        'diamond_express': {
            'nome': 'DiamondExpress',
            'modalidade': 'usuario_nomeado'
        },
        'diamond_web': {
            'nome': 'DiamondWeb',
            'modalidade': 'usuario_nomeado'
        },
        'apontamento': {
            'nome': 'Apontamento',
            'modalidade': 'terminal'
        },
        'aps': {
            'nome': 'APS',
            'modalidade': 'usuario_nomeado'
        },
        'maintenance_one': {
            'nome': 'MaintenanceOne',
            'modalidade': 'cnpj'
        },
        'maintenance_web': {
            'nome': 'MaintenanceWeb',
            'modalidade': 'usuario_nomeado'
        },
        'pdm_connect': {
            'nome': 'PDM Connect',
            'modalidade': 'usuario_nomeado'
        }
    }
    
    return jsonify(licencas), 200


@proposta_bp.route('/propostas/<int:proposta_id>/pdf', methods=['GET'])
def gerar_pdf_proposta(proposta_id):
    """Gerar PDF da proposta"""
    try:
        proposta = Proposta.query.get(proposta_id)
        
        if not proposta:
            return jsonify({'erro': 'Proposta não encontrada'}), 404
        
        # Criar gerador de PDF
        pdf_generator = PDFGenerator()
        
        # Criar arquivo temporário
        with tempfile.NamedTemporaryFile(delete=False, suffix='.pdf') as temp_file:
            temp_path = temp_file.name
        
        # Gerar PDF
        pdf_path = pdf_generator.gerar_proposta_pdf(proposta, temp_path)
        
        # Nome do arquivo para download
        filename = f"proposta_{proposta.id:06d}_{proposta.empresa.replace(' ', '_')}.pdf"
        
        return send_file(
            pdf_path,
            as_attachment=True,
            download_name=filename,
            mimetype='application/pdf'
        )
        
    except Exception as e:
        return jsonify({'erro': f'Erro ao gerar PDF: {str(e)}'}), 500

@proposta_bp.route('/propostas/<int:proposta_id>/preview', methods=['GET'])
def preview_proposta(proposta_id):
    """Obter preview da proposta para visualização"""
    try:
        proposta = Proposta.query.get(proposta_id)
        
        if not proposta:
            return jsonify({'erro': 'Proposta não encontrada'}), 404
        
        # Carregar escopos dos serviços
        escopos_path = os.path.join(os.path.dirname(__file__), '..', 'escopos_servicos.json')
        escopos = {}
        try:
            with open(escopos_path, 'r', encoding='utf-8') as f:
                escopos = json.load(f)
        except FileNotFoundError:
            pass
        
        # Preparar dados para preview
        servicos_selecionados = []
        servicos = proposta.get_servicos()
        
        # Mapeamento de nomes de serviços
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
        
        # Mapeamento para escopos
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
        
        for servico_key, config in servicos.items():
            if config.get('selecionado', False):
                nome = nomes_servicos.get(servico_key, servico_key)
                escopo_key = mapeamento_escopo.get(servico_key)
                escopo_texto = ''
                
                if escopo_key and escopo_key in escopos:
                    escopo_texto = escopos[escopo_key].get('scope', '')
                
                servicos_selecionados.append({
                    'nome': nome,
                    'escopo': escopo_texto
                })
        
        preview_data = {
            'proposta': proposta.to_dict(),
            'servicos_com_escopo': servicos_selecionados
        }
        
        return jsonify(preview_data), 200
        
    except Exception as e:
        return jsonify({'erro': f'Erro ao gerar preview: {str(e)}'}), 500
