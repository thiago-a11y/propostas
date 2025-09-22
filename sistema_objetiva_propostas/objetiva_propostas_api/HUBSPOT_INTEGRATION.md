# Integração com HubSpot CRM

## Visão Geral

Este documento descreve a integração entre o Sistema de Configuração de Propostas da Objetiva e o HubSpot CRM. A integração permite sincronizar propostas, empresas, contatos e deals automaticamente.

## Configuração

### 1. Chave da API do HubSpot

Configure a variável de ambiente `HUBSPOT_API_KEY` com sua chave de API privada do HubSpot:

```bash
export HUBSPOT_API_KEY="sua_chave_api_aqui"
```

### 2. Campos Customizados no HubSpot

Para funcionalidade completa, crie os seguintes campos customizados no HubSpot:

#### Para Deals (Negócios):
- `canal_vendas` (Texto) - Canal de vendas da proposta
- `condicao_pagamento` (Texto) - Condição de pagamento (3x, 4x, 5x, 6x)
- `servicos_selecionados` (Texto longo) - JSON dos serviços selecionados
- `licencas_selecionadas` (Texto longo) - JSON das licenças selecionadas

## Endpoints da API

### Sincronização

#### POST `/api/hubspot/sync/proposta/{id}`
Sincroniza uma proposta específica com o HubSpot.

**Parâmetros:**
- `id` (path): ID da proposta

**Body (opcional):**
```json
{
  "email_contato": "contato@empresa.com"
}
```

**Resposta de sucesso:**
```json
{
  "mensagem": "Proposta sincronizada com sucesso",
  "hubspot_ids": {
    "deal_id": "123456789",
    "empresa_id": "987654321",
    "contato_id": "456789123"
  }
}
```

#### POST `/api/hubspot/sync/batch`
Sincroniza múltiplas propostas em lote.

**Body:**
```json
{
  "proposta_ids": [1, 2, 3],
  "emails_contato": {
    "1": "contato1@empresa.com",
    "2": "contato2@empresa.com"
  }
}
```

### Busca

#### GET `/api/hubspot/empresas/buscar?nome={nome}`
Busca empresa no HubSpot pelo nome.

#### GET `/api/hubspot/contatos/buscar?email={email}`
Busca contato no HubSpot pelo email.

#### GET `/api/hubspot/vendedores`
Lista todos os vendedores disponíveis no HubSpot.

### Configuração

#### GET `/api/hubspot/config/test`
Testa a configuração da integração.

**Resposta:**
```json
{
  "configurado": true,
  "conexao_ok": true,
  "total_vendedores": 5,
  "api_key_configurada": true
}
```

#### GET `/api/hubspot/mapping/campos`
Retorna o mapeamento de campos entre o sistema e o HubSpot.

### Webhooks

#### POST `/api/hubspot/webhook/proposta`
Recebe atualizações de status de propostas.

**Body:**
```json
{
  "proposta_id": "1",
  "status_anterior": "rascunho",
  "status_atual": "enviada"
}
```

## Fluxo de Sincronização

### 1. Sincronização Manual
1. Usuário cria proposta no sistema
2. Usuário clica em "Sincronizar com HubSpot"
3. Sistema busca/cria empresa no HubSpot
4. Sistema busca/cria contato no HubSpot (se email fornecido)
5. Sistema cria deal no HubSpot
6. Sistema associa deal com empresa e contato

### 2. Sincronização Automática (Webhook)
1. Status da proposta é alterado no sistema
2. Sistema envia webhook para HubSpot
3. Deal correspondente é atualizado no HubSpot

## Mapeamento de Dados

### Empresa (Company)
| Sistema | HubSpot | Tipo | Obrigatório |
|---------|---------|------|-------------|
| empresa | name | string | Sim |
| - | domain | string | Não |
| - | industry | string | Não |

### Contato (Contact)
| Sistema | HubSpot | Tipo | Obrigatório |
|---------|---------|------|-------------|
| vendedor | firstname/lastname | string | Não |
| email_contato | email | string | Não |
| - | phone | string | Não |

### Deal (Negócio)
| Sistema | HubSpot | Tipo | Obrigatório |
|---------|---------|------|-------------|
| id + empresa | dealname | string | Sim |
| total | amount | number | Sim |
| status | dealstage | enum | Sim |
| canal_vendas | canal_vendas* | string | Não |
| condicao_pagamento | condicao_pagamento* | string | Não |
| servicos | servicos_selecionados* | json | Não |
| licencas | licencas_selecionadas* | json | Não |

*Campos customizados que precisam ser criados no HubSpot

## Mapeamento de Status

| Sistema | HubSpot Stage |
|---------|---------------|
| rascunho | appointmentscheduled |
| enviada | qualifiedtobuy |
| aprovada | presentationscheduled |
| fechada | closedwon |
| perdida | closedlost |

## Tratamento de Erros

A integração possui tratamento robusto de erros:

- **Erro de autenticação**: Verifica se a API key está configurada
- **Erro de rede**: Retry automático para falhas temporárias
- **Dados inválidos**: Validação antes do envio
- **Duplicatas**: Busca antes de criar para evitar duplicação

## Logs e Monitoramento

Todos os eventos de sincronização são logados:

- Tentativas de sincronização
- Sucessos e falhas
- IDs criados no HubSpot
- Erros detalhados

## Segurança

- API key armazenada como variável de ambiente
- Validação de dados de entrada
- Rate limiting respeitado
- HTTPS obrigatório para webhooks

## Limitações

- Rate limit da API do HubSpot: 100 requests/10 segundos
- Campos customizados precisam ser criados manualmente
- Sincronização é unidirecional (Sistema → HubSpot)
- Webhooks requerem endpoint público

## Exemplo de Uso

```python
from src.services.hubspot_integration import HubSpotIntegration

# Inicializar cliente
hubspot = HubSpotIntegration(api_key="sua_api_key")

# Sincronizar proposta
proposta_data = {
    'id': 1,
    'empresa': 'Empresa Teste Ltda',
    'vendedor': 'João Silva',
    'total': 49500.00,
    'canal_vendas': 'Direto',
    'condicao_pagamento': '4x',
    'servicos': {...},
    'licencas': {...}
}

resultado = hubspot.sincronizar_proposta(proposta_data)
print(f"Deal criado: {resultado['deal_id']}")
```

## Suporte

Para problemas com a integração:

1. Verifique se a API key está configurada
2. Teste a conexão com `/api/hubspot/config/test`
3. Consulte os logs de erro
4. Verifique se os campos customizados foram criados no HubSpot
