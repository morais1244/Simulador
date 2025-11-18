# Guia de Execução - Sistema de Simulação Logística

## 🚀 Como Rodar o Programa com Simulador Realista e Política Inteligente

Este guia mostra como executar o sistema de simulação logística utilizando o **simulador realista** e a **política inteligente** para otimização de roteamento.

## 📋 Pré-requisitos

1. **Python 3.8+** instalado no sistema
2. Dependências instaladas:
   ```bash
   pip install -r requirements.txt
   ```

## 🎯 Opções de Execução

### 1. Execução Completa com Detalhes (Recomendado)

Para executar com simulador realista e política inteligente com saída detalhada:

```bash
python main_realistic_intelligent.py
```

**Características:**
- ✅ Simulador realista com timing preciso
- 🧠 Política inteligente com otimização de rotas
- 📊 Relatórios detalhados de performance
- 🎯 Análise completa de métricas

### 2. Execução Simplificada

Para uma execução mais rápida com resumo dos resultados:

```bash
python run_realistic_simulation.py
```

**Opções disponíveis:**
- `--simulator realistic` - Usa simulador realista (padrão)
- `--policy intelligent` - Usa política inteligente (padrão)
- `--quiet` - Modo silencioso (apenas resultados finais)
- `--horizon 600` - Define horizonte de tempo personalizado

### 3. Comparação de Configurações

Para comparar diferentes combinações de simulador e política:

```bash
python compare_configurations.py
```

Este script testa todas as combinações:
- Basic + Basic
- Basic + Intelligent
- Realistic + Basic
- **Realistic + Intelligent** ⭐ (configuração recomendada)

## 📊 Interpretação dos Resultados

### Métricas Principais

- **Taxa de Entrega no Prazo**: % de pedidos entregues antes do deadline
- **Distância Total**: Unidades de distância percorridas pela frota
- **Utilização de Capacidade**: % média de uso da capacidade dos veículos
- **Eficiência de Rotas**: Entregas por unidade de distância

### Classificação de Performance

| Taxa de Sucesso | Avaliação | Símbolo |
|------------------|-----------|---------|
| ≥ 90% | Excelente | 🎉 |
| 75-89% | Muito Bom | ✅ |
| 60-74% | Regular | ⚠️ |
| < 60% | Baixo | ❌ |

## 🔧 Personalização

### Modificar Dados de Entrada

Edite o arquivo `simulation_inputs.json` para testar diferentes cenários:

```json
{
  "locations": { ... },     // Locais da rede
  "arcs": [ ... ],         // Conexões entre locais
  "orders": [ ... ],       // Pedidos a entregar
  "fleet": [ ... ]         // Frota de veículos
}
```

### Ajustar Horizonte de Tempo

```bash
python run_realistic_simulation.py --horizon 720  # 12 horas
```

### Usar Diferentes Políticas

```bash
# Política básica (aleatória)
python run_realistic_simulation.py --policy basic

# Política inteligente (otimizada) - RECOMENDADA
python run_realistic_simulation.py --policy intelligent
```

## 🧠 Diferenças entre Configurações

### Simulador Realista vs Básico

**Simulador Realista:**
- ✅ Timing preciso de operações
- ✅ Considera tempo de carga/descarga
- ✅ Simula movimento real dos veículos
- ✅ Eventos agendados temporalmente
- ✅ Métricas detalhadas de performance

**Simulador Básico:**
- ⚠️ Simplificado para testes rápidos
- ⚠️ Não considera tempos operacionais
- ⚠️ Métricas básicas apenas

### Política Inteligente vs Básica

**Política Inteligente:**
- 🧠 Priorização por urgência dos pedidos
- 🧠 Otimização de rotas baseada em distância
- 🧠 Análise de custo-benefício para movimentação
- 🧠 Evita ociosidade desnecessária
- 🧠 Considera capacidade e disponibilidade

**Política Básica:**
- 🎲 Seleção aleatória de destinos
- 🎲 Sem otimização de rotas
- 🎲 Adequada apenas para testes

## 📈 Exemplo de Saída

```
🚀 SISTEMA DE SIMULAÇÃO LOGÍSTICA
   Simulador Realista + Política Inteligente
==================================================

✅ Dados carregados: 4 locais, 6 pedidos, 2 veículos

[Simulação detalhada aqui...]

============================================================
RESUMO EXECUTIVO
============================================================
Taxa de Sucesso: 66.67%
Eficiência Operacional: 21.91%
Otimização de Rotas: 0.0128 entregas/unidade de distância
⚠️  PERFORMANCE REGULAR. Há espaço para melhorias.
```

## 🔍 Depuração e Análise

### Para Análise Detalhada

1. Use `main_realistic_intelligent.py` para ver cada movimento
2. Analise as rotas dos veículos no relatório final
3. Verifique tempos de entrega vs deadlines dos pedidos

### Para Debugging

```bash
python debug_simulation.py  # Se disponível
```

## 🎯 Recomendações de Uso

1. **Para Desenvolvimento**: Use configuração padrão (Realistic + Intelligent)
2. **Para Testes Rápidos**: Use `--quiet` para resultados resumidos
3. **Para Comparações**: Use `compare_configurations.py`
4. **Para Produção**: Ajuste horizonte conforme necessário

## 📞 Suporte

- Consulte `README.md` para informações gerais
- Veja `Descritivo desafio.md` para contexto do problema
- Execute testes com `python -m pytest tests/`

---

**🎉 Configuração Recomendada:**
```bash
python main_realistic_intelligent.py
```

Esta é a configuração mais avançada que oferece a melhor simulação da realidade com otimização inteligente de rotas!