"""
Testes de integração da API
"""

import os
import pytest
from unittest.mock import patch
from httpx import AsyncClient, ASGITransport
from godmode.api.server import app


@pytest.mark.asyncio
async def test_root_endpoint():
    """Testa endpoint raiz"""
    async with AsyncClient(transport=ASGITransport(app=app), base_url="http://test") as client:
        response = await client.get("/")
        assert response.status_code == 200
        data = response.json()
        assert data["name"] == "God Mode Task API"
        assert data["status"] == "operational"


@pytest.mark.asyncio
async def test_health_endpoint():
    """Testa health check"""
    async with AsyncClient(transport=ASGITransport(app=app), base_url="http://test") as client:
        response = await client.get("/health")
        assert response.status_code == 200
        data = response.json()
        assert data["status"] == "healthy"
        assert "timestamp" in data
        assert "executor" in data


@pytest.mark.asyncio
async def test_create_product_task():
    """Testa criação de tarefa de produto"""
    # Mock da variável de ambiente para evitar side effects
    with patch.dict(os.environ, {"BLING_API_KEY": "test_api_key"}):
        async with AsyncClient(transport=ASGITransport(app=app), base_url="http://test") as client:
            product_data = {
                "nome": "Produto Teste",
                "codigo": "TEST-001",
                "preco": 100.00
            }
            response = await client.post("/tasks/bling/product", json=product_data)
            assert response.status_code == 200
            data = response.json()
            assert "task_id" in data
            assert data["status"] == "submitted"
            assert "Produto Teste" in data["message"]


@pytest.mark.asyncio
async def test_create_freight_task():
    """Testa criação de tarefa de frete"""
    async with AsyncClient(transport=ASGITransport(app=app), base_url="http://test") as client:
        freight_data = {
            "origin_zip": "01310-100",
            "dest_zip": "20040-020",
            "weight": 5.0
        }
        response = await client.post("/tasks/freight/quote", json=freight_data)
        assert response.status_code == 200
        data = response.json()
        assert "task_id" in data
        assert data["status"] == "submitted"


@pytest.mark.asyncio
async def test_get_all_tasks():
    """Testa listagem de tarefas"""
    async with AsyncClient(transport=ASGITransport(app=app), base_url="http://test") as client:
        response = await client.get("/tasks")
        assert response.status_code == 200
        data = response.json()
        assert isinstance(data, dict)


@pytest.mark.asyncio
async def test_get_task_not_found():
    """Testa busca de tarefa inexistente"""
    async with AsyncClient(transport=ASGITransport(app=app), base_url="http://test") as client:
        response = await client.get("/tasks/nonexistent_task_id")
        assert response.status_code == 404


if __name__ == "__main__":
    pytest.main([__file__, "-v"])
