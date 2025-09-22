# Sistema de Configuração de Propostas - Objetiva

## Visão Geral

O Sistema de Configuração de Propostas da Objetiva é uma plataforma web completa que permite aos vendedores criar propostas comerciais personalizadas de forma rápida e padronizada. O sistema integra um portal web frontend, uma API backend robusta e conectividade com o CRM HubSpot.

## Arquitetura do Sistema

### Frontend (Portal Web)
- **Tecnologia:** React.js com TypeScript
- **UI Framework:** Tailwind CSS + shadcn/ui
- **Responsabilidades:**
  - Interface de usuário para configuração de propostas
  - Formulários para dados do cliente e seleção de serviços
  - Visualização de propostas geradas
  - Integração com API backend

### Backend (API)
- **Tecnologia:** Flask (Python)
- **Banco de Dados:** SQLite (desenvolvimento) / PostgreSQL (produção)
- **Responsabilidades:**
  - Lógica de negócio para cálculo de valores
  - Geração de documentos PDF
  - Armazenamento de propostas
  - Integração com HubSpot API

### Integração Externa
- **HubSpot CRM:** Sincronização de deals e oportunidades
- **Geração de PDF:** Biblioteca ReportLab para documentos

## Estrutura de Dados

### Dados do Cliente
```json
{
  "empresa": "string",
  "canal_vendas": "string", 
  "vendedor": "string"
}
```

### Licenças de Software
```json
{
  "diamond_indirect": {"quantidade": "number", "modalidade": "usuario_nomeado"},
  "diamond_express": {"quantidade": "number", "modalidade": "usuario_nomeado"},
  "diamond_web": {"quantidade": "number", "modalidade": "usuario_nomeado"},
  "apontamento": {"quantidade": "number", "modalidade": "terminal"},
  "aps": {"quantidade": "number", "modalidade": "usuario_nomeado"},
  "maintenance_one": {"quantidade": "number", "modalidade": "cnpj"},
  "maintenance_web": {"quantidade": "number", "modalidade": "usuario_nomeado"},
  "pdm_connect": {"quantidade": "number", "modalidade": "usuario_nomeado"}
}
```

### Serviços de Implantação
```json
{
  "diamondone_pcp_suprimento": {"selecionado": "boolean", "valor": 30000},
  "mrp": {"selecionado": "boolean", "valor": 15000},
  "orcamento": {"selecionado": "boolean", "valor": 15000},
  "diamond_express": {"selecionado": "boolean", "valor": 35000},
  "apontamento": {"selecionado": "boolean", "valor": 12000},
  "databook": {"selecionado": "boolean", "valor": 12000},
  "separacao_web": {"selecionado": "boolean", "valor": 8000},
  "acompanhamento_beneficiamento_web": {"selecionado": "boolean", "valor": 8000},
  "custos": {"selecionado": "boolean", "valor": 18000},
  "carrosel": {"selecionado": "boolean", "valor": 13000},
  "aps": {"selecionado": "boolean", "valor": 40000},
  "maintenance_one": {"selecionado": "boolean", "valor": 20000},
  "maintenance_web": {"selecionado": "boolean", "valor": 8000},
  "fundicao": {"selecionado": "boolean", "valor": 20000},
  "plano_de_trabalho": {"selecionado": "boolean", "valor": 16500},
  "pdm_connect": {"selecionado": "boolean", "valor": 35000},
  "desenvolvimento": {"selecionado": "boolean", "valor_hora": 220, "quantidade_horas": "number"},
  "acompanhamento_pos_golive": {"selecionado": "boolean", "valor": 8500}
}
```

## API Endpoints

### Propostas
- `POST /api/propostas` - Criar nova proposta
- `GET /api/propostas/{id}` - Obter proposta específica
- `PUT /api/propostas/{id}` - Atualizar proposta
- `GET /api/propostas` - Listar todas as propostas
- `POST /api/propostas/{id}/gerar-pdf` - Gerar documento PDF

### Configuração
- `GET /api/servicos` - Obter lista de serviços disponíveis
- `GET /api/licencas` - Obter tipos de licença disponíveis

### HubSpot Integration
- `POST /api/hubspot/sync/{proposta_id}` - Sincronizar proposta com HubSpot

## Lógica de Negócio

### Cálculo de Valores
1. **Soma dos Serviços Selecionados:** Valor base dos serviços de implantação
2. **Desenvolvimento:** Quantidade de horas × R$ 220,00
3. **Subtotal:** Soma de todos os serviços selecionados
4. **Gerenciamento:** 10% do subtotal
5. **Total Final:** Subtotal + Gerenciamento

### Geração de Escopo Dinâmico
- Para cada serviço selecionado, incluir o texto de escopo correspondente
- Utilizar arquivo `escopos_servicos.json` como fonte de conteúdo
- Formatação automática em seções organizadas

### Condições de Pagamento
- Opções: 3x, 4x, 5x ou 6x sem juros
- Cálculo automático do valor das parcelas

## Fluxo de Trabalho

1. **Preenchimento de Dados:** Vendedor insere dados do cliente
2. **Seleção de Licenças:** Escolha e quantificação das licenças necessárias
3. **Seleção de Serviços:** Marcação dos serviços de implantação
4. **Configuração de Pagamento:** Definição das condições de pagamento
5. **Geração da Proposta:** Sistema calcula valores e gera documento
6. **Sincronização CRM:** Dados são enviados automaticamente para o HubSpot

## Requisitos Técnicos

### Performance
- Tempo de resposta da API < 2 segundos
- Geração de PDF < 5 segundos
- Interface responsiva para desktop e mobile

### Segurança
- Autenticação de usuários
- Validação de dados de entrada
- Logs de auditoria para todas as operações

### Escalabilidade
- Arquitetura preparada para múltiplos usuários simultâneos
- Banco de dados otimizado para consultas frequentes
- Cache de conteúdo estático

## Próximos Passos

1. **Fase 2:** Desenvolvimento da API backend
2. **Fase 3:** Criação do portal web frontend  
3. **Fase 4:** Sistema de geração de propostas
4. **Fase 5:** Integração com HubSpot
5. **Fase 6:** Testes e documentação final
