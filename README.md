# God Mode Task System 🚀

Sistema de delegação de tarefas com **maestria e desempenho God Mode** para automação de processos de e-commerce.

## 🎯 Funcionalidades Principais

### 1. **Cadastro de Produtos no Bling**
- Cadastro automatizado de produtos
- Validação automática de dados
- Execução assíncrona de alta performance
- Retry automático em caso de falhas

### 2. **Criação de Notas Fiscais**
- Geração automática de NF-e
- Validação de campos obrigatórios
- Priorização de tarefas críticas
- Formatação automática dos dados

### 3. **Cotação de Fretes**
- Consulta **paralela** em múltiplas transportadoras:
  - Correios (PAC e SEDEX)
  - Jadlog
  - Azul Cargo
  - Total Express
- Identificação automática da melhor opção (menor preço ou prazo)
- Cache inteligente para otimização

## ⚡ God Mode Performance

### Características de Alta Performance:
- **Execução Assíncrona**: Todas as tarefas executam de forma não-bloqueante
- **Connection Pooling**: Pool de 100 conexões simultâneas
- **Processamento Paralelo**: Múltiplas tarefas executadas simultaneamente
- **Cache Inteligente**: Reduz chamadas desnecessárias à API
- **Retry Automático**: Recuperação automática de falhas temporárias
- **Timeout Configurável**: Previne travamentos
- **Priorização de Tarefas**: Tarefas críticas executam primeiro

## 🚀 Instalação

### Passo 1: Clone o repositório
```bash
git clone https://github.com/caiolnishio/matrixhack.git
cd matrixhack
```

### Passo 2: Crie ambiente virtual
```bash
python -m venv venv
source venv/bin/activate  # Linux/Mac
# ou
venv\Scripts\activate  # Windows
```

### Passo 3: Instale dependências
```bash
pip install -r requirements.txt
```

### Passo 4: Configure variáveis de ambiente
```bash
cp .env.example .env
# Edite o arquivo .env com suas credenciais
```

## 📖 Uso Rápido

### Opção 1: API REST (Recomendado para produção)

**Inicie o servidor:**
```bash
python -m uvicorn godmode.api.server:app --reload
```

Acesse: http://localhost:8000/docs para ver a documentação interativa (Swagger UI)

**Exemplos de requisições:**

#### Cadastrar Produto:
```bash
curl -X POST "http://localhost:8000/tasks/bling/product" \
  -H "Content-Type: application/json" \
  -d '{
    "nome": "Notebook Gamer",
    "codigo": "NB-001",
    "preco": 4500.00,
    "descricao": "Notebook potente para gamers"
  }'
```

#### Criar Nota Fiscal:
```bash
curl -X POST "http://localhost:8000/tasks/bling/invoice" \
  -H "Content-Type: application/json" \
  -d '{
    "numero": "12345",
    "cliente": {"nome": "João Silva", "cpf_cnpj": "123.456.789-00"},
    "itens": [{"codigo": "NB-001", "descricao": "Notebook", "quantidade": 1, "valor": 4500}]
  }'
```

#### Cotar Frete:
```bash
curl -X POST "http://localhost:8000/tasks/freight/quote" \
  -H "Content-Type: application/json" \
  -d '{
    "origin_zip": "01310-100",
    "dest_zip": "20040-020",
    "weight": 5.0
  }'
```

#### Consultar Status da Tarefa:
```bash
curl "http://localhost:8000/tasks/{task_id}"
```

### Opção 2: Uso Direto em Python

```python
import asyncio
from godmode.core.executor import TaskExecutor, TaskPriority
from godmode.integrations.bling import BlingProductTask
from godmode.integrations.freight import FreightQuotationTask

async def main():
    # Cria executor
    executor = TaskExecutor(max_workers=10)
    
    # Cadastra produto
    product_task = BlingProductTask(
        task_id="prod_001",
        api_key="sua_chave_api",
        product_data={
            "nome": "Notebook Gamer",
            "preco": 4500.00
        }
    )
    
    # Cota frete
    freight_task = FreightQuotationTask(
        task_id="freight_001",
        origin_zip="01310-100",
        dest_zip="20040-020",
        weight=5.0
    )
    
    # Executa em paralelo - God Mode!
    results = await executor.execute_batch([product_task, freight_task])
    print(results)

asyncio.run(main())
```

### Opção 3: Executar Exemplos

```bash
python examples.py
```

## 🏗️ Arquitetura

```
godmode/
├── core/              # Núcleo do sistema
│   └── executor.py    # Executor de tarefas assíncrono
├── integrations/      # Integrações com serviços externos
│   ├── bling.py       # Integração Bling
│   └── freight.py     # Sistema de cotação de frete
├── api/              # API REST FastAPI
│   └── server.py     # Servidor HTTP
├── models/           # Modelos de dados
└── utils/            # Utilitários
```

## 🔧 Configuração

Todas as configurações são feitas via arquivo `.env`:

```env
# Bling API
BLING_API_KEY=sua_chave_aqui
BLING_API_URL=https://bling.com.br/Api/v3

# Performance
MAX_WORKERS=10          # Número de workers paralelos
TASK_TIMEOUT=300        # Timeout em segundos
ENABLE_CACHE=True       # Habilita cache
CACHE_TTL=3600          # TTL do cache em segundos

# API
API_HOST=0.0.0.0
API_PORT=8000
DEBUG=True
```

## 📊 Monitoramento

### Health Check
```bash
curl http://localhost:8000/health
```

### Listar Todas as Tarefas
```bash
curl http://localhost:8000/tasks
```

## 🎓 Exemplos Avançados

### Execução em Lote (Batch)
```python
# Cadastra múltiplos produtos em paralelo
tasks = [
    BlingProductTask(
        task_id=f"prod_{i}",
        api_key=api_key,
        product_data={"nome": f"Produto {i}", "preco": i * 100}
    )
    for i in range(1, 11)
]

# God Mode: Executa todos em paralelo!
results = await executor.execute_batch(tasks)
```

### Priorização de Tarefas
```python
# Nota fiscal com prioridade ALTA
invoice_task = BlingInvoiceTask(
    task_id="nf_001",
    api_key=api_key,
    invoice_data=data,
    priority=TaskPriority.HIGH  # Executa primeiro!
)
```

## 🔐 Segurança

- Nunca commite o arquivo `.env` com credenciais reais
- Use variáveis de ambiente em produção
- Implemente autenticação JWT na API (próxima versão)
- Valide todos os dados de entrada

## 🚀 Performance

Benchmarks (ambiente de teste):
- Cadastro de 100 produtos: ~5 segundos
- Cotação de frete (4 transportadoras): ~1 segundo
- Execução paralela de 50 tarefas: ~8 segundos

**God Mode ativado!** ⚡

## 📝 Roadmap

- [ ] Autenticação JWT
- [ ] Webhook para notificações
- [ ] Dashboard web
- [ ] Mais integrações (Mercado Livre, Shopify)
- [ ] Filas com Redis/Celery
- [ ] Métricas com Prometheus

## 🤝 Contribuindo

Contribuições são bem-vindas! Sinta-se à vontade para abrir issues e pull requests.

## 📄 Licença

Este projeto está sob a licença especificada no arquivo LICENSE.

## 👨‍💻 Autor

Desenvolvido com 💙 pela equipe MatrixHack

---

**God Mode Ativado!** 🚀⚡