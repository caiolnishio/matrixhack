"""
God Mode API - FastAPI
API REST para delegação de tarefas com alta performance
"""

from fastapi import FastAPI, HTTPException, BackgroundTasks
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel, Field
from typing import Dict, List, Optional, Any
import uuid
import logging
import os
from datetime import datetime, timezone

from ..core.executor import TaskExecutor, TaskPriority
from ..integrations.bling import BlingProductTask, BlingInvoiceTask
from ..integrations.freight import FreightQuotationTask

# Configuração de logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)

# Inicializa FastAPI
app = FastAPI(
    title="God Mode Task API",
    description="Sistema de delegação de tarefas com maestria e desempenho otimizado",
    version="1.0.0"
)

# CORS
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Executor global
executor = TaskExecutor(max_workers=int(os.getenv("MAX_WORKERS", "10")))


# Modelos Pydantic
class ProductData(BaseModel):
    """Modelo de dados de produto"""
    nome: str = Field(..., description="Nome do produto")
    codigo: Optional[str] = Field(None, description="Código SKU")
    preco: float = Field(..., description="Preço do produto")
    tipo: str = Field("P", description="Tipo (P=Produto, S=Serviço)")
    situacao: str = Field("A", description="Situação (A=Ativo, I=Inativo)")
    descricao_curta: Optional[str] = None
    descricao: Optional[str] = None


class InvoiceItemData(BaseModel):
    """Item da nota fiscal"""
    codigo: str
    descricao: str
    quantidade: float
    valor: float


class InvoiceData(BaseModel):
    """Modelo de dados de nota fiscal"""
    numero: str = Field(..., description="Número da nota fiscal")
    serie: str = Field("1", description="Série da nota")
    tipo: str = Field("S", description="Tipo (S=Saída, E=Entrada)")
    cliente: Dict[str, Any] = Field(..., description="Dados do cliente")
    itens: List[InvoiceItemData] = Field(..., description="Itens da nota")
    natureza_operacao: str = Field("Venda de mercadoria")


class FreightData(BaseModel):
    """Modelo de dados para cotação de frete"""
    origin_zip: str = Field(..., description="CEP de origem")
    dest_zip: str = Field(..., description="CEP de destino")
    weight: float = Field(..., description="Peso em kg")
    dimensions: Optional[Dict[str, float]] = Field(
        None,
        description="Dimensões (height, width, length) em cm"
    )


class TaskResponse(BaseModel):
    """Resposta padrão de tarefa"""
    task_id: str
    status: str
    message: str


# Endpoints
@app.get("/")
async def root():
    """Endpoint raiz"""
    return {
        "name": "God Mode Task API",
        "version": "1.0.0",
        "status": "operational",
        "message": "Sistema de delegação de tarefas com maestria e desempenho God Mode"
    }


@app.get("/health")
async def health_check():
    """Health check"""
    return {
        "status": "healthy",
        "timestamp": datetime.now(timezone.utc).isoformat(),
        "executor": {
            "max_workers": executor.max_workers,
            "active_tasks": len(executor.tasks)
        }
    }


@app.post("/tasks/bling/product", response_model=TaskResponse)
async def create_product(product: ProductData, background_tasks: BackgroundTasks):
    """
    Cadastra produto no Bling
    God Mode: Execução assíncrona com alta performance
    """
    task_id = f"bling_product_{uuid.uuid4()}"
    api_key = os.getenv("BLING_API_KEY", "")
    
    if not api_key:
        raise HTTPException(status_code=500, detail="BLING_API_KEY not configured")
    
    task = BlingProductTask(
        task_id=task_id,
        api_key=api_key,
        product_data=product.model_dump(),
        priority=TaskPriority.NORMAL
    )
    
    await executor.submit(task)
    background_tasks.add_task(executor.execute_task, task)
    
    logger.info(f"Product task {task_id} submitted")
    
    return TaskResponse(
        task_id=task_id,
        status="submitted",
        message=f"Tarefa de cadastro de produto '{product.nome}' submetida"
    )


@app.post("/tasks/bling/invoice", response_model=TaskResponse)
async def create_invoice(invoice: InvoiceData, background_tasks: BackgroundTasks):
    """
    Cria nota fiscal no Bling
    God Mode: Prioridade alta para notas fiscais
    """
    task_id = f"bling_invoice_{uuid.uuid4()}"
    api_key = os.getenv("BLING_API_KEY", "")
    
    if not api_key:
        raise HTTPException(status_code=500, detail="BLING_API_KEY not configured")
    
    task = BlingInvoiceTask(
        task_id=task_id,
        api_key=api_key,
        invoice_data=invoice.model_dump(),
        priority=TaskPriority.HIGH
    )
    
    await executor.submit(task)
    background_tasks.add_task(executor.execute_task, task)
    
    logger.info(f"Invoice task {task_id} submitted")
    
    return TaskResponse(
        task_id=task_id,
        status="submitted",
        message=f"Tarefa de criação de nota fiscal {invoice.numero} submetida"
    )


@app.post("/tasks/freight/quote", response_model=TaskResponse)
async def quote_freight(freight: FreightData, background_tasks: BackgroundTasks):
    """
    Cotação de frete em múltiplas transportadoras
    God Mode: Consulta paralela para máxima velocidade
    """
    task_id = f"freight_quote_{uuid.uuid4()}"
    
    task = FreightQuotationTask(
        task_id=task_id,
        origin_zip=freight.origin_zip,
        dest_zip=freight.dest_zip,
        weight=freight.weight,
        dimensions=freight.dimensions,
        priority=TaskPriority.NORMAL
    )
    
    await executor.submit(task)
    background_tasks.add_task(executor.execute_task, task)
    
    logger.info(f"Freight quotation task {task_id} submitted")
    
    return TaskResponse(
        task_id=task_id,
        status="submitted",
        message=f"Tarefa de cotação de frete submetida"
    )


@app.get("/tasks/{task_id}")
async def get_task_status(task_id: str):
    """
    Consulta status de uma tarefa
    """
    status = executor.get_task_status(task_id)
    
    if not status:
        raise HTTPException(status_code=404, detail="Task not found")
    
    return status


@app.get("/tasks")
async def get_all_tasks():
    """
    Lista todas as tarefas
    """
    return executor.get_all_tasks()


if __name__ == "__main__":
    import uvicorn
    
    host = os.getenv("API_HOST", "0.0.0.0")
    port = int(os.getenv("API_PORT", "8000"))
    
    uvicorn.run(app, host=host, port=port)
