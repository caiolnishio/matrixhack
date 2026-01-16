"""
Exemplos de uso do God Mode Task System
Demonstra a maestria e facilidade de uso do sistema
"""

import asyncio
import os
from dotenv import load_dotenv

from godmode.core.executor import TaskExecutor, TaskPriority
from godmode.integrations.bling import BlingProductTask, BlingInvoiceTask
from godmode.integrations.freight import FreightQuotationTask

# Carrega variáveis de ambiente
load_dotenv()


async def example_product_registration():
    """
    Exemplo 1: Cadastro de produto no Bling
    God Mode: Execução assíncrona e otimizada
    """
    print("\n=== Exemplo 1: Cadastro de Produto ===")
    
    # Dados do produto
    product_data = {
        "nome": "Notebook Gamer XYZ",
        "codigo": "NB-XYZ-001",
        "preco": 4500.00,
        "tipo": "P",
        "situacao": "A",
        "descricao_curta": "Notebook potente para gamers",
        "descricao": "Notebook com processador i7, 16GB RAM, RTX 3060"
    }
    
    # Cria e executa tarefa
    executor = TaskExecutor(max_workers=10)
    
    task = BlingProductTask(
        task_id="product_001",
        api_key=os.getenv("BLING_API_KEY", "demo_key"),
        product_data=product_data,
        priority=TaskPriority.NORMAL
    )
    
    result = await executor.execute_task(task)
    print(f"Resultado: {result}")


async def example_invoice_creation():
    """
    Exemplo 2: Criação de nota fiscal
    God Mode: Prioridade alta e validação automática
    """
    print("\n=== Exemplo 2: Criação de Nota Fiscal ===")
    
    # Dados da nota fiscal
    invoice_data = {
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
    
    executor = TaskExecutor(max_workers=10)
    
    task = BlingInvoiceTask(
        task_id="invoice_001",
        api_key=os.getenv("BLING_API_KEY", "demo_key"),
        invoice_data=invoice_data,
        priority=TaskPriority.HIGH
    )
    
    result = await executor.execute_task(task)
    print(f"Resultado: {result}")


async def example_freight_quotation():
    """
    Exemplo 3: Cotação de frete
    God Mode: Consulta paralela em múltiplas transportadoras
    """
    print("\n=== Exemplo 3: Cotação de Frete ===")
    
    executor = TaskExecutor(max_workers=10)
    
    task = FreightQuotationTask(
        task_id="freight_001",
        origin_zip="01310-100",  # São Paulo
        dest_zip="20040-020",    # Rio de Janeiro
        weight=5.0,              # 5kg
        dimensions={
            "height": 20,
            "width": 30,
            "length": 40
        },
        priority=TaskPriority.NORMAL
    )
    
    result = await executor.execute_task(task)
    print(f"Resultado: {result}")
    
    if result.get("status") == "completed":
        quotations = result.get("result", {}).get("quotations", [])
        print(f"\nTotal de opções: {len(quotations)} transportadoras")
        
        best_price = result.get("result", {}).get("best_price")
        print(f"Melhor preço: R$ {best_price.get('price'):.2f} - {best_price.get('carrier')} ({best_price.get('service')})")
        
        best_delivery = result.get("result", {}).get("best_delivery")
        print(f"Melhor prazo: {best_delivery.get('delivery_days')} dias - {best_delivery.get('carrier')} ({best_delivery.get('service')})")


async def example_batch_execution():
    """
    Exemplo 4: Execução em lote (Batch)
    God Mode: Múltiplas tarefas em paralelo com máxima performance
    """
    print("\n=== Exemplo 4: Execução em Lote ===")
    
    executor = TaskExecutor(max_workers=10)
    
    # Cria múltiplas tarefas
    tasks = [
        BlingProductTask(
            task_id=f"product_{i}",
            api_key=os.getenv("BLING_API_KEY", "demo_key"),
            product_data={
                "nome": f"Produto {i}",
                "codigo": f"PROD-{i:03d}",
                "preco": 100.0 * i,
                "tipo": "P",
                "situacao": "A"
            },
            priority=TaskPriority.NORMAL
        )
        for i in range(1, 6)
    ]
    
    # Adiciona cotações de frete
    tasks.extend([
        FreightQuotationTask(
            task_id=f"freight_{i}",
            origin_zip="01310-100",
            dest_zip=f"200{i}0-020",
            weight=2.0 * i,
            priority=TaskPriority.NORMAL
        )
        for i in range(1, 4)
    ])
    
    # Executa todas em paralelo - God Mode!
    print(f"Executando {len(tasks)} tarefas em paralelo...")
    results = await executor.execute_batch(tasks)
    
    print(f"\nResultados:")
    for i, result in enumerate(results):
        if isinstance(result, dict):
            print(f"Tarefa {i+1}: {result.get('status')} - {result.get('execution_time', 0):.2f}s")


async def main():
    """
    Demonstração completa do God Mode
    """
    print("=" * 60)
    print("GOD MODE TASK SYSTEM - Demonstração Completa")
    print("Sistema de delegação de tarefas com maestria e performance")
    print("=" * 60)
    
    # Executa exemplos
    await example_product_registration()
    await example_invoice_creation()
    await example_freight_quotation()
    await example_batch_execution()
    
    print("\n" + "=" * 60)
    print("Demonstração concluída com sucesso!")
    print("=" * 60)


if __name__ == "__main__":
    asyncio.run(main())
