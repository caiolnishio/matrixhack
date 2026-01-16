# God Mode Task System - API Reference

## REST API Endpoints

Base URL: `http://localhost:8000`

### 1. Health Check

**GET** `/health`

Verifica o status do sistema.

**Response:**
```json
{
  "status": "healthy",
  "timestamp": "2026-01-16T03:30:00.000Z",
  "executor": {
    "max_workers": 10,
    "active_tasks": 5
  }
}
```

### 2. Root Endpoint

**GET** `/`

Informações básicas da API.

**Response:**
```json
{
  "name": "God Mode Task API",
  "version": "1.0.0",
  "status": "operational",
  "message": "Sistema de delegação de tarefas com maestria e desempenho God Mode"
}
```

### 3. Cadastrar Produto no Bling

**POST** `/tasks/bling/product`

Cria tarefa assíncrona para cadastrar produto no Bling.

**Request Body:**
```json
{
  "nome": "Notebook Gamer XYZ",
  "codigo": "NB-XYZ-001",
  "preco": 4500.00,
  "tipo": "P",
  "situacao": "A",
  "descricao_curta": "Notebook potente",
  "descricao": "Notebook com processador i7, 16GB RAM"
}
```

**Response:**
```json
{
  "task_id": "bling_product_abc123",
  "status": "submitted",
  "message": "Tarefa de cadastro de produto 'Notebook Gamer XYZ' submetida"
}
```

### 4. Criar Nota Fiscal

**POST** `/tasks/bling/invoice`

Cria tarefa para gerar nota fiscal no Bling.

**Request Body:**
```json
{
  "numero": "NF-12345",
  "serie": "1",
  "tipo": "S",
  "cliente": {
    "nome": "João Silva",
    "cpf_cnpj": "123.456.789-00",
    "endereco": "Rua ABC, 123",
    "cidade": "São Paulo",
    "uf": "SP",
    "cep": "01234-567"
  },
  "itens": [
    {
      "codigo": "NB-XYZ-001",
      "descricao": "Notebook Gamer XYZ",
      "quantidade": 1,
      "valor": 4500.00
    }
  ],
  "natureza_operacao": "Venda de mercadoria"
}
```

**Response:**
```json
{
  "task_id": "bling_invoice_def456",
  "status": "submitted",
  "message": "Tarefa de criação de nota fiscal NF-12345 submetida"
}
```

### 5. Cotar Frete

**POST** `/tasks/freight/quote`

Cota frete em múltiplas transportadoras simultaneamente.

**Request Body:**
```json
{
  "origin_zip": "01310-100",
  "dest_zip": "20040-020",
  "weight": 5.0,
  "dimensions": {
    "height": 20,
    "width": 30,
    "length": 40
  }
}
```

**Response:**
```json
{
  "task_id": "freight_quote_ghi789",
  "status": "submitted",
  "message": "Tarefa de cotação de frete submetida"
}
```

### 6. Consultar Status de Tarefa

**GET** `/tasks/{task_id}`

Retorna status e resultado de uma tarefa.

**Response:**
```json
{
  "task_id": "freight_quote_ghi789",
  "status": "completed",
  "result": {
    "success": true,
    "quotations": [
      {
        "carrier": "Correios",
        "services": [
          {
            "name": "PAC",
            "price": 25.0,
            "delivery_days": 7,
            "currency": "BRL"
          },
          {
            "name": "SEDEX",
            "price": 37.5,
            "delivery_days": 3,
            "currency": "BRL"
          }
        ]
      }
    ],
    "best_price": {
      "carrier": "Correios",
      "service": "PAC",
      "price": 25.0,
      "delivery_days": 7
    },
    "best_delivery": {
      "carrier": "Correios",
      "service": "SEDEX",
      "price": 37.5,
      "delivery_days": 3
    },
    "total_options": 8
  },
  "error": null,
  "created_at": "2026-01-16T03:30:00.000Z",
  "started_at": "2026-01-16T03:30:01.000Z",
  "completed_at": "2026-01-16T03:30:02.500Z",
  "execution_time": 1.5
}
```

### 7. Listar Todas as Tarefas

**GET** `/tasks`

Lista todas as tarefas e seus status.

**Response:**
```json
{
  "bling_product_abc123": {
    "task_id": "bling_product_abc123",
    "status": "completed",
    "result": {...},
    "execution_time": 2.3
  },
  "freight_quote_ghi789": {
    "task_id": "freight_quote_ghi789",
    "status": "running",
    "result": null,
    "execution_time": null
  }
}
```

## Status de Tarefas

- `pending`: Tarefa criada mas ainda não iniciada
- `running`: Tarefa em execução
- `completed`: Tarefa concluída com sucesso
- `failed`: Tarefa falhou
- `cancelled`: Tarefa cancelada

## Códigos de Resposta HTTP

- `200 OK`: Requisição bem sucedida
- `404 Not Found`: Tarefa não encontrada
- `500 Internal Server Error`: Erro no servidor (ex: API key não configurada)

## Documentação Interativa

Acesse `http://localhost:8000/docs` para documentação interativa Swagger UI com interface para testar todos os endpoints.
