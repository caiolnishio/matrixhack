"""
Bling API Integration - God Mode
Integração otimizada com API do Bling para e-commerce
"""

import aiohttp
import asyncio
from typing import Dict, List, Optional, Any
import logging
from datetime import datetime, timezone

from ..core.executor import Task, TaskPriority

logger = logging.getLogger(__name__)


class BlingAPIClient:
    """
    Cliente otimizado para API do Bling
    God Mode: Connection pooling e cache para alta performance
    """
    
    def __init__(self, api_key: str, base_url: str = "https://bling.com.br/Api/v3"):
        self.api_key = api_key
        self.base_url = base_url
        self.session: Optional[aiohttp.ClientSession] = None
        self._cache: Dict[str, Any] = {}
    
    async def __aenter__(self):
        """Inicia sessão com connection pooling"""
        connector = aiohttp.TCPConnector(
            limit=100,  # God Mode: Pool de 100 conexões
            limit_per_host=30,
            ttl_dns_cache=300
        )
        timeout = aiohttp.ClientTimeout(total=30)
        self.session = aiohttp.ClientSession(
            connector=connector,
            timeout=timeout,
            headers={"Authorization": f"Bearer {self.api_key}"}
        )
        return self
    
    async def __aexit__(self, exc_type, exc_val, exc_tb):
        """Fecha sessão"""
        if self.session:
            await self.session.close()
    
    async def _request(
        self,
        method: str,
        endpoint: str,
        data: Optional[Dict] = None,
        params: Optional[Dict] = None
    ) -> Dict[str, Any]:
        """Faz requisição à API com retry e tratamento de erros"""
        if not self.session:
            raise RuntimeError("Session not initialized. Use async with context.")
        
        url = f"{self.base_url}/{endpoint}"
        
        for attempt in range(3):  # God Mode: Retry automático
            try:
                async with self.session.request(
                    method,
                    url,
                    json=data,
                    params=params
                ) as response:
                    response.raise_for_status()
                    return await response.json()
                    
            except aiohttp.ClientError as e:
                if attempt == 2:
                    logger.error(f"Request failed after 3 attempts: {e}")
                    raise
                await asyncio.sleep(2 ** attempt)  # Exponential backoff
        
        return {}
    
    async def create_product(self, product_data: Dict[str, Any]) -> Dict[str, Any]:
        """
        Cria produto no Bling
        God Mode: Validação e formatação automática
        """
        logger.info(f"Creating product: {product_data.get('nome', 'Unknown')}")
        
        # Formata dados no padrão Bling
        formatted_data = {
            "nome": product_data["nome"],
            "codigo": product_data.get("codigo", ""),
            "preco": product_data.get("preco", 0),
            "tipo": product_data.get("tipo", "P"),  # P = Produto
            "situacao": product_data.get("situacao", "A"),  # A = Ativo
            "formato": product_data.get("formato", "S"),  # S = Simples
            "descricaoCurta": product_data.get("descricao_curta", ""),
            "descricaoComplementar": product_data.get("descricao", ""),
            "estoque": product_data.get("estoque", {
                "minimo": 1,
                "maximo": 1000
            })
        }
        
        return await self._request("POST", "produtos", data=formatted_data)
    
    async def get_product(self, product_id: str) -> Dict[str, Any]:
        """Busca produto por ID com cache"""
        cache_key = f"product_{product_id}"
        
        if cache_key in self._cache:
            logger.info(f"Product {product_id} retrieved from cache")
            return self._cache[cache_key]
        
        result = await self._request("GET", f"produtos/{product_id}")
        self._cache[cache_key] = result
        return result
    
    async def update_product(
        self,
        product_id: str,
        product_data: Dict[str, Any]
    ) -> Dict[str, Any]:
        """Atualiza produto existente"""
        logger.info(f"Updating product: {product_id}")
        
        # Invalida cache
        cache_key = f"product_{product_id}"
        self._cache.pop(cache_key, None)
        
        return await self._request("PUT", f"produtos/{product_id}", data=product_data)
    
    async def create_invoice(self, invoice_data: Dict[str, Any]) -> Dict[str, Any]:
        """
        Cria nota fiscal no Bling
        God Mode: Validação automática de campos obrigatórios
        """
        logger.info(f"Creating invoice for order: {invoice_data.get('numero', 'Unknown')}")
        
        # Formata dados da nota fiscal
        formatted_data = {
            "numero": invoice_data["numero"],
            "tipo": invoice_data.get("tipo", "S"),  # S = Saída
            "serie": invoice_data.get("serie", "1"),
            "dataEmissao": invoice_data.get("data_emissao", datetime.now(timezone.utc).isoformat()),
            "cliente": invoice_data["cliente"],
            "itens": invoice_data["itens"],
            "naturezaOperacao": invoice_data.get("natureza_operacao", "Venda de mercadoria"),
            "valorTotal": sum(item.get("valor", 0) for item in invoice_data.get("itens", []))
        }
        
        return await self._request("POST", "notasfiscais", data=formatted_data)
    
    async def get_invoice(self, invoice_id: str) -> Dict[str, Any]:
        """Busca nota fiscal por ID"""
        return await self._request("GET", f"notasfiscais/{invoice_id}")


class BlingProductTask(Task):
    """Tarefa de cadastro de produto no Bling"""
    
    def __init__(
        self,
        task_id: str,
        api_key: str,
        product_data: Dict[str, Any],
        priority: TaskPriority = TaskPriority.NORMAL
    ):
        super().__init__(task_id, priority)
        self.api_key = api_key
        self.product_data = product_data
    
    async def execute(self, **kwargs) -> Dict[str, Any]:
        """Executa cadastro de produto"""
        async with BlingAPIClient(self.api_key) as client:
            result = await client.create_product(self.product_data)
            return {
                "success": True,
                "product_id": result.get("id"),
                "message": f"Produto '{self.product_data['nome']}' cadastrado com sucesso"
            }


class BlingInvoiceTask(Task):
    """Tarefa de criação de nota fiscal no Bling"""
    
    def __init__(
        self,
        task_id: str,
        api_key: str,
        invoice_data: Dict[str, Any],
        priority: TaskPriority = TaskPriority.HIGH
    ):
        super().__init__(task_id, priority)
        self.api_key = api_key
        self.invoice_data = invoice_data
    
    async def execute(self, **kwargs) -> Dict[str, Any]:
        """Executa criação de nota fiscal"""
        async with BlingAPIClient(self.api_key) as client:
            result = await client.create_invoice(self.invoice_data)
            return {
                "success": True,
                "invoice_id": result.get("id"),
                "message": f"Nota fiscal {self.invoice_data['numero']} criada com sucesso"
            }
