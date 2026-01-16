"""
Testes básicos do God Mode Task System
"""

import asyncio
import pytest
from godmode.core.executor import Task, TaskExecutor, TaskStatus, TaskPriority


class SimpleTask(Task):
    """Tarefa simples para teste"""
    
    def __init__(self, task_id: str, delay: float = 0.1, should_fail: bool = False):
        super().__init__(task_id)
        self.delay = delay
        self.should_fail = should_fail
    
    async def execute(self, **kwargs):
        await asyncio.sleep(self.delay)
        if self.should_fail:
            raise Exception("Task failed intentionally")
        return {"message": "Success", "task_id": self.task_id}


@pytest.mark.asyncio
async def test_task_executor_creation():
    """Testa criação do executor"""
    executor = TaskExecutor(max_workers=5)
    assert executor.max_workers == 5
    assert len(executor.tasks) == 0


@pytest.mark.asyncio
async def test_simple_task_execution():
    """Testa execução de tarefa simples"""
    executor = TaskExecutor(max_workers=5)
    task = SimpleTask("test_001", delay=0.1)
    
    result = await executor.execute_task(task)
    
    assert result["status"] == TaskStatus.COMPLETED.value
    assert result["task_id"] == "test_001"
    assert result["result"]["message"] == "Success"
    assert result["execution_time"] is not None


@pytest.mark.asyncio
async def test_task_failure():
    """Testa tratamento de falha"""
    executor = TaskExecutor(max_workers=5)
    task = SimpleTask("test_002", should_fail=True)
    
    result = await executor.execute_task(task)
    
    assert result["status"] == TaskStatus.FAILED.value
    assert result["error"] is not None


@pytest.mark.asyncio
async def test_batch_execution():
    """Testa execução em lote"""
    executor = TaskExecutor(max_workers=10)
    
    tasks = [SimpleTask(f"batch_{i}", delay=0.1) for i in range(5)]
    
    results = await executor.execute_batch(tasks)
    
    assert len(results) == 5
    for result in results:
        assert result["status"] == TaskStatus.COMPLETED.value


@pytest.mark.asyncio
async def test_task_priority():
    """Testa priorização de tarefas"""
    executor = TaskExecutor(max_workers=2)
    
    # Cria tarefas com diferentes prioridades
    tasks = [
        SimpleTask("low", delay=0.1),
        SimpleTask("high", delay=0.1),
    ]
    tasks[0].priority = TaskPriority.LOW
    tasks[1].priority = TaskPriority.HIGH
    
    results = await executor.execute_batch(tasks)
    
    assert len(results) == 2


def test_task_status_enum():
    """Testa enumeração de status"""
    assert TaskStatus.PENDING.value == "pending"
    assert TaskStatus.RUNNING.value == "running"
    assert TaskStatus.COMPLETED.value == "completed"
    assert TaskStatus.FAILED.value == "failed"


def test_task_priority_enum():
    """Testa enumeração de prioridade"""
    assert TaskPriority.LOW.value == 1
    assert TaskPriority.NORMAL.value == 2
    assert TaskPriority.HIGH.value == 3
    assert TaskPriority.CRITICAL.value == 4


if __name__ == "__main__":
    pytest.main([__file__, "-v"])
