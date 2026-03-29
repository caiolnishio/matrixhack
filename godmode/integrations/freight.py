"""
Freight Quotation System - God Mode
Sistema de cotação de fretes otimizado
"""

import aiohttp
import asyncio
from typing import Dict, List, Optional, Any
import logging
from decimal import Decimal

from ..core.executor import Task, TaskPriority

logger = logging.getLogger(__name__)


class FreightQuotation:
    """
    Sistema de cotação de fretes
    God Mode: Consulta múltiplas transportadoras em paralelo
    """
    
    def __init__(self):
        self.carriers = ["correios", "jadlog", "azul", "total"]
        self._cache: Dict[str, Any] = {}
    
    async def calculate_correios(
        self,
        origin_zip: str,
        dest_zip: str,
        weight: float,
        dimensions: Dict[str, float]
    ) -> Dict[str, Any]:
        """Calcula frete dos Correios (PAC e SEDEX)"""
        # Simulação - Em produção, usar API real dos Correios
        base_price = weight * 5.0
        pac_price = base_price
        sedex_price = base_price * 1.5
        
        return {
            "carrier": "Correios",
            "services": [
                {
                    "name": "PAC",
                    "price": pac_price,
                    "delivery_days": 7,
                    "currency": "BRL"
                },
                {
                    "name": "SEDEX",
                    "price": sedex_price,
                    "delivery_days": 3,
                    "currency": "BRL"
                }
            ]
        }
    
    async def calculate_jadlog(
        self,
        origin_zip: str,
        dest_zip: str,
        weight: float,
        dimensions: Dict[str, float]
    ) -> Dict[str, Any]:
        """Calcula frete Jadlog"""
        base_price = weight * 4.5
        
        return {
            "carrier": "Jadlog",
            "services": [
                {
                    "name": "Jadlog Package",
                    "price": base_price,
                    "delivery_days": 5,
                    "currency": "BRL"
                },
                {
                    "name": "Jadlog Express",
                    "price": base_price * 1.3,
                    "delivery_days": 2,
                    "currency": "BRL"
                }
            ]
        }
    
    async def calculate_azul(
        self,
        origin_zip: str,
        dest_zip: str,
        weight: float,
        dimensions: Dict[str, float]
    ) -> Dict[str, Any]:
        """Calcula frete Azul Cargo"""
        base_price = weight * 6.0
        
        return {
            "carrier": "Azul Cargo",
            "services": [
                {
                    "name": "Azul Cargo Express",
                    "price": base_price,
                    "delivery_days": 2,
                    "currency": "BRL"
                }
            ]
        }
    
    async def calculate_total(
        self,
        origin_zip: str,
        dest_zip: str,
        weight: float,
        dimensions: Dict[str, float]
    ) -> Dict[str, Any]:
        """Calcula frete Total Express"""
        base_price = weight * 4.8
        
        return {
            "carrier": "Total Express",
            "services": [
                {
                    "name": "Total Convencional",
                    "price": base_price,
                    "delivery_days": 6,
                    "currency": "BRL"
                },
                {
                    "name": "Total Express",
                    "price": base_price * 1.4,
                    "delivery_days": 3,
                    "currency": "BRL"
                }
            ]
        }
    
    async def quote_all(
        self,
        origin_zip: str,
        dest_zip: str,
        weight: float,
        dimensions: Optional[Dict[str, float]] = None
    ) -> List[Dict[str, Any]]:
        """
        Cotação em múltiplas transportadoras - God Mode Performance
        Executa todas as consultas em paralelo para máxima velocidade
        """
        if dimensions is None:
            dimensions = {"height": 10, "width": 10, "length": 10}
        
        cache_key = f"{origin_zip}_{dest_zip}_{weight}"
        if cache_key in self._cache:
            logger.info("Freight quotation retrieved from cache")
            return self._cache[cache_key]
        
        logger.info(f"Quoting freight from {origin_zip} to {dest_zip}")
        
        # God Mode: Executa todas as cotações em paralelo
        results = await asyncio.gather(
            self.calculate_correios(origin_zip, dest_zip, weight, dimensions),
            self.calculate_jadlog(origin_zip, dest_zip, weight, dimensions),
            self.calculate_azul(origin_zip, dest_zip, weight, dimensions),
            self.calculate_total(origin_zip, dest_zip, weight, dimensions),
            return_exceptions=True
        )
        
        # Filtra erros e formata resultado
        valid_results = [r for r in results if isinstance(r, dict)]
        
        # Cache resultado
        self._cache[cache_key] = valid_results
        
        return valid_results
    
    def get_best_option(
        self,
        quotations: List[Dict[str, Any]],
        criteria: str = "price"
    ) -> Optional[Dict[str, Any]]:
        """
        Retorna melhor opção de frete baseado em critério
        criteria: 'price' (menor preço) ou 'delivery' (menor prazo)
        """
        all_services = []
        for quotation in quotations:
            for service in quotation.get("services", []):
                all_services.append({
                    "carrier": quotation["carrier"],
                    "service": service["name"],
                    "price": service["price"],
                    "delivery_days": service["delivery_days"],
                    "currency": service["currency"]
                })
        
        if not all_services:
            return None
        
        if criteria == "price":
            return min(all_services, key=lambda x: x["price"])
        elif criteria == "delivery":
            return min(all_services, key=lambda x: x["delivery_days"])
        
        return all_services[0]


class FreightQuotationTask(Task):
    """Tarefa de cotação de frete"""
    
    def __init__(
        self,
        task_id: str,
        origin_zip: str,
        dest_zip: str,
        weight: float,
        dimensions: Optional[Dict[str, float]] = None,
        priority: TaskPriority = TaskPriority.NORMAL
    ):
        super().__init__(task_id, priority)
        self.origin_zip = origin_zip
        self.dest_zip = dest_zip
        self.weight = weight
        self.dimensions = dimensions
    
    async def execute(self, **kwargs) -> Dict[str, Any]:
        """Executa cotação de frete"""
        quoter = FreightQuotation()
        quotations = await quoter.quote_all(
            self.origin_zip,
            self.dest_zip,
            self.weight,
            self.dimensions
        )
        
        best_price = quoter.get_best_option(quotations, "price")
        best_delivery = quoter.get_best_option(quotations, "delivery")
        
        return {
            "success": True,
            "quotations": quotations,
            "best_price": best_price,
            "best_delivery": best_delivery,
            "total_options": sum(len(q.get("services", [])) for q in quotations)
        }
