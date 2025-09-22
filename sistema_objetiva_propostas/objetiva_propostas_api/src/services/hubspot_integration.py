import requests
import json
import os
from datetime import datetime
from typing import Dict, List, Optional, Any

class HubSpotIntegration:
    """
    Classe para integração com HubSpot CRM
    """
    
    def __init__(self, api_key: str = None):
        """
        Inicializar integração com HubSpot
        
        Args:
            api_key: Chave da API do HubSpot (se não fornecida, busca em variável de ambiente)
        """
        self.api_key = api_key or os.getenv('HUBSPOT_API_KEY')
        self.base_url = 'https://api.hubapi.com'
        self.headers = {
            'Authorization': f'Bearer {self.api_key}',
            'Content-Type': 'application/json'
        }
    
    def _make_request(self, method: str, endpoint: str, data: Dict = None) -> Dict:
        """
        Fazer requisição para a API do HubSpot
        
        Args:
            method: Método HTTP (GET, POST, PUT, DELETE)
            endpoint: Endpoint da API
            data: Dados para enviar na requisição
            
        Returns:
            Resposta da API em formato dict
        """
        url = f"{self.base_url}{endpoint}"
        
        try:
            if method.upper() == 'GET':
                response = requests.get(url, headers=self.headers, params=data)
            elif method.upper() == 'POST':
                response = requests.post(url, headers=self.headers, json=data)
            elif method.upper() == 'PUT':
                response = requests.put(url, headers=self.headers, json=data)
            elif method.upper() == 'DELETE':
                response = requests.delete(url, headers=self.headers)
            else:
                raise ValueError(f"Método HTTP não suportado: {method}")
            
            response.raise_for_status()
            return response.json() if response.content else {}
            
        except requests.exceptions.RequestException as e:
            raise Exception(f"Erro na requisição para HubSpot: {str(e)}")
    
    def buscar_empresa(self, nome_empresa: str) -> Optional[Dict]:
        """
        Buscar empresa no HubSpot pelo nome
        
        Args:
            nome_empresa: Nome da empresa para buscar
            
        Returns:
            Dados da empresa se encontrada, None caso contrário
        """
        endpoint = '/crm/v3/objects/companies/search'
        
        search_data = {
            "filterGroups": [
                {
                    "filters": [
                        {
                            "propertyName": "name",
                            "operator": "CONTAINS_TOKEN",
                            "value": nome_empresa
                        }
                    ]
                }
            ],
            "properties": [
                "name",
                "domain",
                "industry",
                "phone",
                "city",
                "state",
                "country"
            ]
        }
        
        try:
            response = self._make_request('POST', endpoint, search_data)
            results = response.get('results', [])
            
            if results:
                return results[0]  # Retorna a primeira empresa encontrada
            return None
            
        except Exception as e:
            print(f"Erro ao buscar empresa: {str(e)}")
            return None
    
    def criar_empresa(self, dados_empresa: Dict) -> Optional[Dict]:
        """
        Criar nova empresa no HubSpot
        
        Args:
            dados_empresa: Dados da empresa para criar
            
        Returns:
            Dados da empresa criada
        """
        endpoint = '/crm/v3/objects/companies'
        
        company_data = {
            "properties": {
                "name": dados_empresa.get('nome'),
                "domain": dados_empresa.get('domain', ''),
                "industry": dados_empresa.get('industria', ''),
                "phone": dados_empresa.get('telefone', ''),
                "city": dados_empresa.get('cidade', ''),
                "state": dados_empresa.get('estado', ''),
                "country": dados_empresa.get('pais', 'Brasil')
            }
        }
        
        try:
            response = self._make_request('POST', endpoint, company_data)
            return response
            
        except Exception as e:
            print(f"Erro ao criar empresa: {str(e)}")
            return None
    
    def buscar_contato(self, email: str) -> Optional[Dict]:
        """
        Buscar contato no HubSpot pelo email
        
        Args:
            email: Email do contato para buscar
            
        Returns:
            Dados do contato se encontrado, None caso contrário
        """
        endpoint = f'/crm/v3/objects/contacts/{email}'
        
        params = {
            "idProperty": "email",
            "properties": [
                "firstname",
                "lastname",
                "email",
                "phone",
                "jobtitle",
                "company"
            ]
        }
        
        try:
            response = self._make_request('GET', endpoint, params)
            return response
            
        except Exception as e:
            print(f"Erro ao buscar contato: {str(e)}")
            return None
    
    def criar_contato(self, dados_contato: Dict) -> Optional[Dict]:
        """
        Criar novo contato no HubSpot
        
        Args:
            dados_contato: Dados do contato para criar
            
        Returns:
            Dados do contato criado
        """
        endpoint = '/crm/v3/objects/contacts'
        
        contact_data = {
            "properties": {
                "firstname": dados_contato.get('nome', '').split()[0] if dados_contato.get('nome') else '',
                "lastname": ' '.join(dados_contato.get('nome', '').split()[1:]) if dados_contato.get('nome') else '',
                "email": dados_contato.get('email', ''),
                "phone": dados_contato.get('telefone', ''),
                "jobtitle": dados_contato.get('cargo', ''),
                "company": dados_contato.get('empresa', '')
            }
        }
        
        try:
            response = self._make_request('POST', endpoint, contact_data)
            return response
            
        except Exception as e:
            print(f"Erro ao criar contato: {str(e)}")
            return None
    
    def criar_deal(self, dados_proposta: Dict) -> Optional[Dict]:
        """
        Criar deal (negócio) no HubSpot baseado na proposta
        
        Args:
            dados_proposta: Dados da proposta para criar o deal
            
        Returns:
            Dados do deal criado
        """
        endpoint = '/crm/v3/objects/deals'
        
        # Mapear estágio baseado no status da proposta
        stage_mapping = {
            'rascunho': 'appointmentscheduled',
            'enviada': 'qualifiedtobuy',
            'aprovada': 'presentationscheduled',
            'fechada': 'closedwon',
            'perdida': 'closedlost'
        }
        
        deal_data = {
            "properties": {
                "dealname": f"Proposta {dados_proposta.get('id', '')} - {dados_proposta.get('empresa', '')}",
                "amount": str(dados_proposta.get('total', 0)),
                "dealstage": stage_mapping.get(dados_proposta.get('status', 'rascunho'), 'appointmentscheduled'),
                "pipeline": "default",
                "closedate": dados_proposta.get('data_fechamento', ''),
                "hubspot_owner_id": dados_proposta.get('vendedor_id', ''),
                # Campos customizados para dados específicos da Objetiva
                "canal_vendas": dados_proposta.get('canal_vendas', ''),
                "condicao_pagamento": dados_proposta.get('condicao_pagamento', ''),
                "servicos_selecionados": json.dumps(dados_proposta.get('servicos', {})),
                "licencas_selecionadas": json.dumps(dados_proposta.get('licencas', {}))
            }
        }
        
        try:
            response = self._make_request('POST', endpoint, deal_data)
            return response
            
        except Exception as e:
            print(f"Erro ao criar deal: {str(e)}")
            return None
    
    def atualizar_deal(self, deal_id: str, dados_atualizacao: Dict) -> Optional[Dict]:
        """
        Atualizar deal existente no HubSpot
        
        Args:
            deal_id: ID do deal no HubSpot
            dados_atualizacao: Dados para atualizar
            
        Returns:
            Dados do deal atualizado
        """
        endpoint = f'/crm/v3/objects/deals/{deal_id}'
        
        update_data = {
            "properties": dados_atualizacao
        }
        
        try:
            response = self._make_request('PUT', endpoint, update_data)
            return response
            
        except Exception as e:
            print(f"Erro ao atualizar deal: {str(e)}")
            return None
    
    def associar_deal_empresa(self, deal_id: str, company_id: str) -> bool:
        """
        Associar deal com empresa no HubSpot
        
        Args:
            deal_id: ID do deal
            company_id: ID da empresa
            
        Returns:
            True se associação foi bem-sucedida
        """
        endpoint = f'/crm/v3/objects/deals/{deal_id}/associations/companies/{company_id}/deal_to_company'
        
        try:
            self._make_request('PUT', endpoint)
            return True
            
        except Exception as e:
            print(f"Erro ao associar deal com empresa: {str(e)}")
            return False
    
    def associar_deal_contato(self, deal_id: str, contact_id: str) -> bool:
        """
        Associar deal com contato no HubSpot
        
        Args:
            deal_id: ID do deal
            contact_id: ID do contato
            
        Returns:
            True se associação foi bem-sucedida
        """
        endpoint = f'/crm/v3/objects/deals/{deal_id}/associations/contacts/{contact_id}/deal_to_contact'
        
        try:
            self._make_request('PUT', endpoint)
            return True
            
        except Exception as e:
            print(f"Erro ao associar deal com contato: {str(e)}")
            return False
    
    def sincronizar_proposta(self, proposta_data: Dict) -> Dict:
        """
        Sincronizar proposta completa com HubSpot
        
        Args:
            proposta_data: Dados completos da proposta
            
        Returns:
            Resultado da sincronização com IDs criados
        """
        resultado = {
            'sucesso': False,
            'empresa_id': None,
            'contato_id': None,
            'deal_id': None,
            'erros': []
        }
        
        try:
            # 1. Buscar ou criar empresa
            empresa = self.buscar_empresa(proposta_data.get('empresa', ''))
            if not empresa:
                empresa_dados = {
                    'nome': proposta_data.get('empresa', ''),
                    'industria': 'Software',
                    'pais': 'Brasil'
                }
                empresa = self.criar_empresa(empresa_dados)
            
            if empresa:
                resultado['empresa_id'] = empresa.get('id')
            else:
                resultado['erros'].append('Falha ao criar/encontrar empresa')
            
            # 2. Buscar ou criar contato (se dados disponíveis)
            if proposta_data.get('email_contato'):
                contato = self.buscar_contato(proposta_data.get('email_contato'))
                if not contato:
                    contato_dados = {
                        'nome': proposta_data.get('vendedor', ''),
                        'email': proposta_data.get('email_contato'),
                        'empresa': proposta_data.get('empresa', '')
                    }
                    contato = self.criar_contato(contato_dados)
                
                if contato:
                    resultado['contato_id'] = contato.get('id')
                else:
                    resultado['erros'].append('Falha ao criar/encontrar contato')
            
            # 3. Criar deal
            deal = self.criar_deal(proposta_data)
            if deal:
                resultado['deal_id'] = deal.get('id')
                
                # 4. Associar deal com empresa
                if resultado['empresa_id']:
                    self.associar_deal_empresa(resultado['deal_id'], resultado['empresa_id'])
                
                # 5. Associar deal com contato (se disponível)
                if resultado['contato_id']:
                    self.associar_deal_contato(resultado['deal_id'], resultado['contato_id'])
                
                resultado['sucesso'] = True
            else:
                resultado['erros'].append('Falha ao criar deal')
        
        except Exception as e:
            resultado['erros'].append(f'Erro geral na sincronização: {str(e)}')
        
        return resultado
    
    def obter_vendedores(self) -> List[Dict]:
        """
        Obter lista de vendedores (usuários) do HubSpot
        
        Returns:
            Lista de vendedores disponíveis
        """
        endpoint = '/crm/v3/owners'
        
        try:
            response = self._make_request('GET', endpoint)
            return response.get('results', [])
            
        except Exception as e:
            print(f"Erro ao obter vendedores: {str(e)}")
            return []
    
    def webhook_proposta_atualizada(self, proposta_id: str, status_anterior: str, status_atual: str) -> bool:
        """
        Processar webhook quando proposta é atualizada
        
        Args:
            proposta_id: ID da proposta
            status_anterior: Status anterior da proposta
            status_atual: Status atual da proposta
            
        Returns:
            True se processamento foi bem-sucedido
        """
        try:
            # Mapear mudanças de status para estágios do HubSpot
            stage_mapping = {
                'rascunho': 'appointmentscheduled',
                'enviada': 'qualifiedtobuy',
                'aprovada': 'presentationscheduled',
                'fechada': 'closedwon',
                'perdida': 'closedlost'
            }
            
            novo_stage = stage_mapping.get(status_atual)
            if not novo_stage:
                return False
            
            # Buscar deal associado à proposta
            # (Implementar lógica para encontrar deal baseado no ID da proposta)
            
            # Atualizar estágio do deal
            # deal_id = self.buscar_deal_por_proposta(proposta_id)
            # if deal_id:
            #     self.atualizar_deal(deal_id, {'dealstage': novo_stage})
            
            return True
            
        except Exception as e:
            print(f"Erro ao processar webhook: {str(e)}")
            return False
