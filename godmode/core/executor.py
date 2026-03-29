"""
Core Task Executor - God Mode
Sistema de execução de tarefas com alta performance
"""

from abc import ABC, abstractmethod
from typing import Any, Dict, Optional, List
from enum import Enum
import asyncio
import logging
from datetime import datetime, timezone

logger = logging.getLogger(__name__)


class TaskStatus(Enum):
    """Status de execução da tarefa"""
    PENDING = "pending"
    RUNNING = "running"
    COMPLETED = "completed"
    FAILED = "failed"
    CANCELLED = "cancelled"


class TaskPriority(Enum):
    """Prioridade de execução da tarefa"""
    LOW = 1
    NORMAL = 2
    HIGH = 3
    CRITICAL = 4


class Task(ABC):
    """
    Classe base para todas as tarefas do God Mode
    Implementa padrão de execução assíncrona com alta performance
    """
    
    def __init__(
        self,
        task_id: str,
        priority: TaskPriority = TaskPriority.NORMAL,
        timeout: int = 300
    ):
        self.task_id = task_id
        self.priority = priority
        self.timeout = timeout
        self.status = TaskStatus.PENDING
        self.result: Optional[Any] = None
        self.error: Optional[str] = None
        self.created_at = datetime.now(timezone.utc)
        self.started_at: Optional[datetime] = None
        self.completed_at: Optional[datetime] = None
    
    @abstractmethod
    async def execute(self, **kwargs) -> Any:
        """Executa a tarefa - Deve ser implementado por cada tarefa específica"""
        pass
    
    async def run(self, **kwargs) -> Dict[str, Any]:
        """
        Executa a tarefa com tratamento de erros e timeout
        God Mode: Performance otimizada com async/await
        """
        self.status = TaskStatus.RUNNING
        self.started_at = datetime.now(timezone.utc)
        
        try:
            # Executa com timeout para evitar travamento
            self.result = await asyncio.wait_for(
                self.execute(**kwargs),
                timeout=self.timeout
            )
            self.status = TaskStatus.COMPLETED
            logger.info(f"Task {self.task_id} completed successfully")
            
        except asyncio.TimeoutError:
            self.status = TaskStatus.FAILED
            self.error = f"Task timeout after {self.timeout} seconds"
            logger.error(f"Task {self.task_id} timed out")
            
        except Exception as e:
            self.status = TaskStatus.FAILED
            self.error = str(e)
            logger.error(f"Task {self.task_id} failed: {e}")
        
        finally:
            self.completed_at = datetime.now(timezone.utc)
        
        return self.get_result()
    
    def get_result(self) -> Dict[str, Any]:
        """Retorna resultado da tarefa em formato padronizado"""
        return {
            "task_id": self.task_id,
            "status": self.status.value,
            "result": self.result,
            "error": self.error,
            "created_at": self.created_at.isoformat(),
            "started_at": self.started_at.isoformat() if self.started_at else None,
            "completed_at": self.completed_at.isoformat() if self.completed_at else None,
            "execution_time": (
                (self.completed_at - self.started_at).total_seconds()
                if self.started_at and self.completed_at else None
            )
        }


class TaskExecutor:
    """
    Executor de tarefas com God Mode
    Gerencia execução paralela e otimizada de múltiplas tarefas
    """
    
    def __init__(self, max_workers: int = 10):
        self.max_workers = max_workers
        self.tasks: Dict[str, Task] = {}
        self.semaphore = asyncio.Semaphore(max_workers)
        logger.info(f"TaskExecutor initialized with {max_workers} workers")
    
    async def submit(self, task: Task, **kwargs) -> str:
        """Submete uma tarefa para execução"""
        self.tasks[task.task_id] = task
        logger.info(f"Task {task.task_id} submitted")
        return task.task_id
    
    async def execute_task(self, task: Task, **kwargs) -> Dict[str, Any]:
        """Executa uma tarefa com controle de concorrência"""
        async with self.semaphore:
            return await task.run(**kwargs)
    
    async def execute_batch(self, tasks: List[Task], **kwargs) -> List[Dict[str, Any]]:
        """
        Executa múltiplas tarefas em paralelo - God Mode Performance
        Otimizado para alta performance com controle de concorrência
        """
        logger.info(f"Executing batch of {len(tasks)} tasks")
        
        # Ordena por prioridade
        sorted_tasks = sorted(tasks, key=lambda t: t.priority.value, reverse=True)
        
        # Executa em paralelo com controle de semáforo
        results = await asyncio.gather(
            *[self.execute_task(task, **kwargs) for task in sorted_tasks],
            return_exceptions=True
        )
        
        logger.info(f"Batch execution completed")
        return results
    
    def get_task_status(self, task_id: str) -> Optional[Dict[str, Any]]:
        """Retorna status de uma tarefa"""
        task = self.tasks.get(task_id)
        return task.get_result() if task else None
    
    def get_all_tasks(self) -> Dict[str, Dict[str, Any]]:
        """Retorna status de todas as tarefas"""
        return {
            task_id: task.get_result()
            for task_id, task in self.tasks.items()
        }
