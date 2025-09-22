from flask import Blueprint, request, jsonify
from src.services.hubspot_integration import HubSpotIntegration
from src.models.proposta import Proposta, db
import os
import json

hubspot_bp = Blueprint('hubspot', __name__)

def get_hubspot_client():
    """Obter cliente HubSpot configurado"""
    api_key = os.getenv('HUBSPOT_API_KEY')
    if not api_key:
        raise Exception('HUBSPOT_API_KEY não configurada')
    return HubSpotIntegration(api_key)

@hubspot_bp.route('/hubspot/sync/proposta/<int:proposta_id>', methods=['POST'])
def sincronizar_proposta_hubspot(proposta_id):
    """Sincronizar proposta específica com HubSpot"""
    try:
        # Buscar proposta
        proposta = Proposta.query.get(proposta_id)
        if not proposta:
            return jsonify({'erro': 'Proposta não encontrada'}), 404
        
        # Obter cliente HubSpot
        hubspot = get_hubspot_client()
        
        # Preparar dados para sincronização
        proposta_data = proposta.to_dict()
        proposta_data.update({
            'status': 'enviada',  # Status padrão para sincronização
            'data_fechamento': '',  # Pode ser definido posteriormente
            'vendedor_id': '',  # Mapear vendedor para ID do HubSpot
            'email_contato': request.json.get('email_contato', '') if request.json else ''
        })
        
        # Sincronizar com HubSpot
        resultado = hubspot.sincronizar_proposta(proposta_data)
        
        if resultado['sucesso']:
            # Salvar IDs do HubSpot na proposta (se necessário, adicionar campos ao modelo)
            # proposta.hubspot_deal_id = resultado['deal_id']
            # proposta.hubspot_empresa_id = resultado['empresa_id']
            # db.session.commit()
            
            return jsonify({
                'mensagem': 'Proposta sincronizada com sucesso',
                'hubspot_ids': {
                    'deal_id': resultado['deal_id'],
                    'empresa_id': resultado['empresa_id'],
                    'contato_id': resultado['contato_id']
                }
            }), 200
        else:
            return jsonify({
                'erro': 'Falha na sincronização',
                'detalhes': resultado['erros']
            }), 400
    
    except Exception as e:
        return jsonify({'erro': f'Erro interno: {str(e)}'}), 500

@hubspot_bp.route('/hubspot/empresas/buscar', methods=['GET'])
def buscar_empresas_hubspot():
    """Buscar empresas no HubSpot"""
    try:
        nome_empresa = request.args.get('nome', '')
        if not nome_empresa:
            return jsonify({'erro': 'Nome da empresa é obrigatório'}), 400
        
        hubspot = get_hubspot_client()
        empresa = hubspot.buscar_empresa(nome_empresa)
        
        if empresa:
            return jsonify({
                'encontrada': True,
                'empresa': {
                    'id': empresa.get('id'),
                    'nome': empresa.get('properties', {}).get('name', ''),
                    'domain': empresa.get('properties', {}).get('domain', ''),
                    'industria': empresa.get('properties', {}).get('industry', ''),
                    'telefone': empresa.get('properties', {}).get('phone', ''),
                    'cidade': empresa.get('properties', {}).get('city', ''),
                    'estado': empresa.get('properties', {}).get('state', '')
                }
            }), 200
        else:
            return jsonify({'encontrada': False}), 200
    
    except Exception as e:
        return jsonify({'erro': f'Erro ao buscar empresa: {str(e)}'}), 500

@hubspot_bp.route('/hubspot/contatos/buscar', methods=['GET'])
def buscar_contatos_hubspot():
    """Buscar contatos no HubSpot"""
    try:
        email = request.args.get('email', '')
        if not email:
            return jsonify({'erro': 'Email é obrigatório'}), 400
        
        hubspot = get_hubspot_client()
        contato = hubspot.buscar_contato(email)
        
        if contato:
            return jsonify({
                'encontrado': True,
                'contato': {
                    'id': contato.get('id'),
                    'nome': f"{contato.get('properties', {}).get('firstname', '')} {contato.get('properties', {}).get('lastname', '')}".strip(),
                    'email': contato.get('properties', {}).get('email', ''),
                    'telefone': contato.get('properties', {}).get('phone', ''),
                    'cargo': contato.get('properties', {}).get('jobtitle', ''),
                    'empresa': contato.get('properties', {}).get('company', '')
                }
            }), 200
        else:
            return jsonify({'encontrado': False}), 200
    
    except Exception as e:
        return jsonify({'erro': f'Erro ao buscar contato: {str(e)}'}), 500

@hubspot_bp.route('/hubspot/vendedores', methods=['GET'])
def listar_vendedores_hubspot():
    """Listar vendedores disponíveis no HubSpot"""
    try:
        hubspot = get_hubspot_client()
        vendedores = hubspot.obter_vendedores()
        
        vendedores_formatados = []
        for vendedor in vendedores:
            vendedores_formatados.append({
                'id': vendedor.get('id'),
                'nome': f"{vendedor.get('firstName', '')} {vendedor.get('lastName', '')}".strip(),
                'email': vendedor.get('email', ''),
                'ativo': vendedor.get('archived', False) == False
            })
        
        return jsonify({
            'vendedores': vendedores_formatados
        }), 200
    
    except Exception as e:
        return jsonify({'erro': f'Erro ao listar vendedores: {str(e)}'}), 500

@hubspot_bp.route('/hubspot/webhook/proposta', methods=['POST'])
def webhook_proposta():
    """Webhook para receber atualizações de propostas"""
    try:
        data = request.get_json()
        
        # Validar dados do webhook
        required_fields = ['proposta_id', 'status_anterior', 'status_atual']
        for field in required_fields:
            if field not in data:
                return jsonify({'erro': f'Campo obrigatório ausente: {field}'}), 400
        
        hubspot = get_hubspot_client()
        sucesso = hubspot.webhook_proposta_atualizada(
            data['proposta_id'],
            data['status_anterior'],
            data['status_atual']
        )
        
        if sucesso:
            return jsonify({'mensagem': 'Webhook processado com sucesso'}), 200
        else:
            return jsonify({'erro': 'Falha ao processar webhook'}), 400
    
    except Exception as e:
        return jsonify({'erro': f'Erro no webhook: {str(e)}'}), 500

@hubspot_bp.route('/hubspot/config/test', methods=['GET'])
def testar_configuracao_hubspot():
    """Testar configuração da integração com HubSpot"""
    try:
        api_key = os.getenv('HUBSPOT_API_KEY')
        if not api_key:
            return jsonify({
                'configurado': False,
                'erro': 'HUBSPOT_API_KEY não configurada'
            }), 200
        
        hubspot = get_hubspot_client()
        
        # Testar conexão listando vendedores
        vendedores = hubspot.obter_vendedores()
        
        return jsonify({
            'configurado': True,
            'conexao_ok': True,
            'total_vendedores': len(vendedores),
            'api_key_configurada': bool(api_key)
        }), 200
    
    except Exception as e:
        return jsonify({
            'configurado': True,
            'conexao_ok': False,
            'erro': str(e)
        }), 200

@hubspot_bp.route('/hubspot/sync/batch', methods=['POST'])
def sincronizar_propostas_lote():
    """Sincronizar múltiplas propostas em lote"""
    try:
        data = request.get_json()
        proposta_ids = data.get('proposta_ids', [])
        
        if not proposta_ids:
            return jsonify({'erro': 'Lista de IDs de propostas é obrigatória'}), 400
        
        hubspot = get_hubspot_client()
        resultados = []
        
        for proposta_id in proposta_ids:
            try:
                proposta = Proposta.query.get(proposta_id)
                if not proposta:
                    resultados.append({
                        'proposta_id': proposta_id,
                        'sucesso': False,
                        'erro': 'Proposta não encontrada'
                    })
                    continue
                
                proposta_data = proposta.to_dict()
                proposta_data.update({
                    'status': 'enviada',
                    'data_fechamento': '',
                    'vendedor_id': '',
                    'email_contato': data.get('emails_contato', {}).get(str(proposta_id), '')
                })
                
                resultado = hubspot.sincronizar_proposta(proposta_data)
                
                resultados.append({
                    'proposta_id': proposta_id,
                    'sucesso': resultado['sucesso'],
                    'hubspot_ids': {
                        'deal_id': resultado.get('deal_id'),
                        'empresa_id': resultado.get('empresa_id'),
                        'contato_id': resultado.get('contato_id')
                    } if resultado['sucesso'] else None,
                    'erros': resultado.get('erros', [])
                })
                
            except Exception as e:
                resultados.append({
                    'proposta_id': proposta_id,
                    'sucesso': False,
                    'erro': str(e)
                })
        
        # Estatísticas
        total = len(resultados)
        sucessos = sum(1 for r in resultados if r['sucesso'])
        falhas = total - sucessos
        
        return jsonify({
            'mensagem': 'Sincronização em lote concluída',
            'estatisticas': {
                'total': total,
                'sucessos': sucessos,
                'falhas': falhas
            },
            'resultados': resultados
        }), 200
    
    except Exception as e:
        return jsonify({'erro': f'Erro na sincronização em lote: {str(e)}'}), 500

@hubspot_bp.route('/hubspot/mapping/campos', methods=['GET'])
def obter_mapeamento_campos():
    """Obter mapeamento de campos entre sistema e HubSpot"""
    mapeamento = {
        'empresa': {
            'sistema': ['empresa'],
            'hubspot': ['name'],
            'tipo': 'string',
            'obrigatorio': True
        },
        'canal_vendas': {
            'sistema': ['canal_vendas'],
            'hubspot': ['canal_vendas'],  # Campo customizado
            'tipo': 'string',
            'obrigatorio': False
        },
        'vendedor': {
            'sistema': ['vendedor'],
            'hubspot': ['hubspot_owner_id'],
            'tipo': 'string',
            'obrigatorio': False
        },
        'valor_total': {
            'sistema': ['total'],
            'hubspot': ['amount'],
            'tipo': 'number',
            'obrigatorio': True
        },
        'condicao_pagamento': {
            'sistema': ['condicao_pagamento'],
            'hubspot': ['condicao_pagamento'],  # Campo customizado
            'tipo': 'string',
            'obrigatorio': False
        },
        'servicos': {
            'sistema': ['servicos'],
            'hubspot': ['servicos_selecionados'],  # Campo customizado
            'tipo': 'json',
            'obrigatorio': False
        },
        'licencas': {
            'sistema': ['licencas'],
            'hubspot': ['licencas_selecionadas'],  # Campo customizado
            'tipo': 'json',
            'obrigatorio': False
        }
    }
    
    return jsonify({
        'mapeamento': mapeamento,
        'observacoes': [
            'Campos customizados precisam ser criados no HubSpot',
            'Mapeamento de vendedor requer ID do usuário no HubSpot',
            'Campos JSON são armazenados como string no HubSpot'
        ]
    }), 200
