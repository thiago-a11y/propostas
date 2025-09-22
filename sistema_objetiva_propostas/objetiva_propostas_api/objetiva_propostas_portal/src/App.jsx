import { useState } from 'react'
import { Button } from '@/components/ui/button.jsx'
import { Card, CardContent, CardDescription, CardHeader, CardTitle } from '@/components/ui/card.jsx'
import { Input } from '@/components/ui/input.jsx'
import { Label } from '@/components/ui/label.jsx'
import { Select, SelectContent, SelectItem, SelectTrigger, SelectValue } from '@/components/ui/select.jsx'
import { Checkbox } from '@/components/ui/checkbox.jsx'
import { Separator } from '@/components/ui/separator.jsx'
import { Badge } from '@/components/ui/badge.jsx'
import { Calculator, FileText, Building2, User, CreditCard } from 'lucide-react'
import './App.css'

function App() {
  const [dadosCliente, setDadosCliente] = useState({
    empresa: '',
    canalVendas: '',
    vendedor: ''
  })

  const [licencas, setLicencas] = useState({
    diamond_indirect: { quantidade: 0 },
    diamond_express: { quantidade: 0 },
    diamond_web: { quantidade: 0 },
    apontamento: { quantidade: 0 },
    aps: { quantidade: 0 },
    maintenance_one: { quantidade: 0 },
    maintenance_web: { quantidade: 0 },
    pdm_connect: { quantidade: 0 }
  })

  const [servicos, setServicos] = useState({
    diamondone_pcp_suprimento: { selecionado: false },
    mrp: { selecionado: false },
    orcamento: { selecionado: false },
    diamond_express: { selecionado: false },
    apontamento: { selecionado: false },
    databook: { selecionado: false },
    separacao_web: { selecionado: false },
    acompanhamento_beneficiamento_web: { selecionado: false },
    custos: { selecionado: false },
    carrosel: { selecionado: false },
    aps: { selecionado: false },
    maintenance_one: { selecionado: false },
    maintenance_web: { selecionado: false },
    fundicao: { selecionado: false },
    plano_de_trabalho: { selecionado: false },
    pdm_connect: { selecionado: false },
    desenvolvimento: { selecionado: false, quantidade_horas: 0 },
    acompanhamento_pos_golive: { selecionado: false }
  })

  const [condicaoPagamento, setCondicaoPagamento] = useState('4x')

  // Valores dos serviços
  const valoresServicos = {
    diamondone_pcp_suprimento: 30000,
    mrp: 15000,
    orcamento: 15000,
    diamond_express: 35000,
    apontamento: 12000,
    databook: 12000,
    separacao_web: 8000,
    acompanhamento_beneficiamento_web: 8000,
    custos: 18000,
    carrosel: 13000,
    aps: 40000,
    maintenance_one: 20000,
    maintenance_web: 8000,
    fundicao: 20000,
    plano_de_trabalho: 16500,
    pdm_connect: 35000,
    acompanhamento_pos_golive: 8500
  }

  // Nomes dos serviços
  const nomesServicos = {
    diamondone_pcp_suprimento: 'DiamondOne (PCP/Suprimento)',
    mrp: 'MRP',
    orcamento: 'Orçamento',
    diamond_express: 'Diamond Express',
    apontamento: 'Apontamento',
    databook: 'DataBook',
    separacao_web: 'Separação Web',
    acompanhamento_beneficiamento_web: 'Acompanhamento/Beneficiamento Web',
    custos: 'Custos',
    carrosel: 'Carrossel',
    aps: 'APS',
    maintenance_one: 'MaintenanceOne',
    maintenance_web: 'MaintenanceWeb',
    fundicao: 'Fundição',
    plano_de_trabalho: 'Plano de Trabalho',
    pdm_connect: 'PDM Connect',
    desenvolvimento: 'Desenvolvimento',
    acompanhamento_pos_golive: 'Acompanhamento Pós Go-live'
  }

  // Nomes das licenças
  const nomesLicencas = {
    diamond_indirect: 'Diamond Indirect',
    diamond_express: 'DiamondExpress',
    diamond_web: 'DiamondWeb',
    apontamento: 'Apontamento',
    aps: 'APS',
    maintenance_one: 'MaintenanceOne',
    maintenance_web: 'MaintenanceWeb',
    pdm_connect: 'PDM Connect'
  }

  // Modalidades das licenças
  const modalidadesLicencas = {
    diamond_indirect: 'Usuário Nomeado',
    diamond_express: 'Usuário Nomeado',
    diamond_web: 'Usuário Nomeado',
    apontamento: 'Terminal',
    aps: 'Usuário Nomeado',
    maintenance_one: 'CNPJ',
    maintenance_web: 'Usuário Nomeado',
    pdm_connect: 'Usuário Nomeado'
  }

  // Calcular valores
  const calcularSubtotal = () => {
    let subtotal = 0
    
    Object.keys(servicos).forEach(servico => {
      if (servicos[servico].selecionado) {
        if (servico === 'desenvolvimento') {
          subtotal += (servicos[servico].quantidade_horas || 0) * 220
        } else {
          subtotal += valoresServicos[servico] || 0
        }
      }
    })
    
    return subtotal
  }

  const subtotal = calcularSubtotal()
  const gerenciamento = subtotal * 0.10
  const total = subtotal + gerenciamento
  const valorParcela = total / parseInt(condicaoPagamento.replace('x', ''))

  const formatarMoeda = (valor) => {
    return new Intl.NumberFormat('pt-BR', {
      style: 'currency',
      currency: 'BRL'
    }).format(valor)
  }

  const handleServicoChange = (servico, checked) => {
    setServicos(prev => ({
      ...prev,
      [servico]: { ...prev[servico], selecionado: checked }
    }))
  }

  const handleHorasDesenvolvimento = (horas) => {
    setServicos(prev => ({
      ...prev,
      desenvolvimento: { ...prev.desenvolvimento, quantidade_horas: parseInt(horas) || 0 }
    }))
  }

  const handleLicencaChange = (licenca, quantidade) => {
    setLicencas(prev => ({
      ...prev,
      [licenca]: { quantidade: parseInt(quantidade) || 0 }
    }))
  }

  const gerarProposta = async () => {
    const propostaData = {
      empresa: dadosCliente.empresa,
      canal_vendas: dadosCliente.canalVendas,
      vendedor: dadosCliente.vendedor,
      licencas: licencas,
      servicos: servicos,
      condicao_pagamento: condicaoPagamento
    }

    try {
      const response = await fetch('/api/propostas', {
        method: 'POST',
        headers: {
          'Content-Type': 'application/json'
        },
        body: JSON.stringify(propostaData)
      })

      if (response.ok) {
        const resultado = await response.json()
        alert(`Proposta criada com sucesso! ID: ${resultado.proposta.id}`)
      } else {
        const erro = await response.json()
        alert(`Erro ao criar proposta: ${erro.erro}`)
      }
    } catch (error) {
      alert(`Erro de conexão: ${error.message}`)
    }
  }

  return (
    <div className="min-h-screen bg-gradient-to-br from-blue-50 to-indigo-100 p-4">
      <div className="max-w-6xl mx-auto space-y-6">
        {/* Header */}
        <div className="text-center py-8">
          <h1 className="text-4xl font-bold text-gray-900 mb-2">
            Configurador de Propostas
          </h1>
          <p className="text-lg text-gray-600">
            Sistema Objetiva - DiamondOne
          </p>
        </div>

        {/* Dados do Cliente */}
        <Card>
          <CardHeader>
            <CardTitle className="flex items-center gap-2">
              <Building2 className="h-5 w-5" />
              Dados do Cliente
            </CardTitle>
            <CardDescription>
              Informações básicas da empresa e responsáveis pela venda
            </CardDescription>
          </CardHeader>
          <CardContent className="grid grid-cols-1 md:grid-cols-3 gap-4">
            <div className="space-y-2">
              <Label htmlFor="empresa">Empresa</Label>
              <Input
                id="empresa"
                placeholder="Nome da empresa"
                value={dadosCliente.empresa}
                onChange={(e) => setDadosCliente(prev => ({ ...prev, empresa: e.target.value }))}
              />
            </div>
            <div className="space-y-2">
              <Label htmlFor="canal">Canal de Vendas</Label>
              <Input
                id="canal"
                placeholder="Canal de vendas"
                value={dadosCliente.canalVendas}
                onChange={(e) => setDadosCliente(prev => ({ ...prev, canalVendas: e.target.value }))}
              />
            </div>
            <div className="space-y-2">
              <Label htmlFor="vendedor">Vendedor</Label>
              <Input
                id="vendedor"
                placeholder="Nome do vendedor"
                value={dadosCliente.vendedor}
                onChange={(e) => setDadosCliente(prev => ({ ...prev, vendedor: e.target.value }))}
              />
            </div>
          </CardContent>
        </Card>

        {/* Licenças */}
        <Card>
          <CardHeader>
            <CardTitle className="flex items-center gap-2">
              <User className="h-5 w-5" />
              Licenças de Software
            </CardTitle>
            <CardDescription>
              Selecione as licenças necessárias e suas quantidades
            </CardDescription>
          </CardHeader>
          <CardContent>
            <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-4 gap-4">
              {Object.keys(licencas).map(licenca => (
                <div key={licenca} className="space-y-2">
                  <Label className="text-sm font-medium">{nomesLicencas[licenca]}</Label>
                  <Badge variant="outline" className="text-xs">
                    {modalidadesLicencas[licenca]}
                  </Badge>
                  <Input
                    type="number"
                    min="0"
                    placeholder="Quantidade"
                    value={licencas[licenca].quantidade}
                    onChange={(e) => handleLicencaChange(licenca, e.target.value)}
                  />
                </div>
              ))}
            </div>
          </CardContent>
        </Card>

        {/* Serviços de Implantação */}
        <Card>
          <CardHeader>
            <CardTitle className="flex items-center gap-2">
              <FileText className="h-5 w-5" />
              Serviços de Implantação
            </CardTitle>
            <CardDescription>
              Selecione os serviços que serão incluídos na proposta
            </CardDescription>
          </CardHeader>
          <CardContent>
            <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
              {Object.keys(servicos).map(servico => (
                <div key={servico} className="flex items-center justify-between p-3 border rounded-lg">
                  <div className="flex items-center space-x-3">
                    <Checkbox
                      id={servico}
                      checked={servicos[servico].selecionado}
                      onCheckedChange={(checked) => handleServicoChange(servico, checked)}
                    />
                    <div>
                      <Label htmlFor={servico} className="text-sm font-medium cursor-pointer">
                        {nomesServicos[servico]}
                      </Label>
                      {servico === 'desenvolvimento' && servicos[servico].selecionado && (
                        <div className="mt-2">
                          <Input
                            type="number"
                            min="0"
                            placeholder="Quantidade de horas"
                            className="w-32"
                            value={servicos[servico].quantidade_horas}
                            onChange={(e) => handleHorasDesenvolvimento(e.target.value)}
                          />
                        </div>
                      )}
                    </div>
                  </div>
                  <div className="text-right">
                    {servico === 'desenvolvimento' ? (
                      <span className="text-sm text-gray-600">R$ 220,00/hora</span>
                    ) : (
                      <span className="font-medium">{formatarMoeda(valoresServicos[servico])}</span>
                    )}
                  </div>
                </div>
              ))}
            </div>
          </CardContent>
        </Card>

        {/* Condições de Pagamento e Resumo */}
        <div className="grid grid-cols-1 lg:grid-cols-2 gap-6">
          {/* Condições de Pagamento */}
          <Card>
            <CardHeader>
              <CardTitle className="flex items-center gap-2">
                <CreditCard className="h-5 w-5" />
                Condições de Pagamento
              </CardTitle>
            </CardHeader>
            <CardContent>
              <div className="space-y-2">
                <Label>Parcelamento</Label>
                <Select value={condicaoPagamento} onValueChange={setCondicaoPagamento}>
                  <SelectTrigger>
                    <SelectValue />
                  </SelectTrigger>
                  <SelectContent>
                    <SelectItem value="3x">3x sem juros</SelectItem>
                    <SelectItem value="4x">4x sem juros</SelectItem>
                    <SelectItem value="5x">5x sem juros</SelectItem>
                    <SelectItem value="6x">6x sem juros</SelectItem>
                  </SelectContent>
                </Select>
              </div>
            </CardContent>
          </Card>

          {/* Resumo Financeiro */}
          <Card>
            <CardHeader>
              <CardTitle className="flex items-center gap-2">
                <Calculator className="h-5 w-5" />
                Resumo Financeiro
              </CardTitle>
            </CardHeader>
            <CardContent className="space-y-4">
              <div className="flex justify-between">
                <span>Subtotal dos Serviços:</span>
                <span className="font-medium">{formatarMoeda(subtotal)}</span>
              </div>
              <div className="flex justify-between">
                <span>Gerenciamento (10%):</span>
                <span className="font-medium">{formatarMoeda(gerenciamento)}</span>
              </div>
              <Separator />
              <div className="flex justify-between text-lg font-bold">
                <span>Total:</span>
                <span className="text-green-600">{formatarMoeda(total)}</span>
              </div>
              <div className="flex justify-between text-sm text-gray-600">
                <span>Valor da Parcela ({condicaoPagamento}):</span>
                <span>{formatarMoeda(valorParcela)}</span>
              </div>
            </CardContent>
          </Card>
        </div>

        {/* Botão Gerar Proposta */}
        <div className="text-center py-6">
          <Button 
            onClick={gerarProposta}
            size="lg"
            className="px-8 py-3 text-lg"
            disabled={!dadosCliente.empresa || !dadosCliente.vendedor || total === 0}
          >
            <FileText className="mr-2 h-5 w-5" />
            Gerar Proposta
          </Button>
        </div>
      </div>
    </div>
  )
}

export default App
