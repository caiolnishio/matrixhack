"""
Utility functions for MatrixHack Automated Agent

This module provides helper functions for the agent system.
"""

import time
import functools
from typing import Any, Callable, Optional
import logging


def retry(max_attempts: int = 3, delay: float = 1.0, 
          exceptions: tuple = (Exception,), logger: Optional[logging.Logger] = None):
    """
    Decorator for retrying function calls with exponential backoff.
    
    Args:
        max_attempts: Maximum number of retry attempts
        delay: Initial delay between retries in seconds
        exceptions: Tuple of exceptions to catch
        logger: Logger instance for logging retry attempts
    """
    def decorator(func: Callable) -> Callable:
        @functools.wraps(func)
        def wrapper(*args, **kwargs) -> Any:
            current_delay = delay
            last_exception = None
            
            for attempt in range(max_attempts):
                try:
                    return func(*args, **kwargs)
                except exceptions as e:
                    last_exception = e
                    if logger:
                        logger.warning(
                            f"Attempt {attempt + 1}/{max_attempts} failed for {func.__name__}: {str(e)}"
                        )
                    
                    if attempt < max_attempts - 1:
                        time.sleep(current_delay)
                        current_delay *= 2  # Exponential backoff
                    else:
                        if logger:
                            logger.error(f"All {max_attempts} attempts failed for {func.__name__}")
            
            raise last_exception
        
        return wrapper
    return decorator


def timer(func: Callable) -> Callable:
    """
    Decorator to measure function execution time.
    
    Args:
        func: Function to measure
    """
    @functools.wraps(func)
    def wrapper(*args, **kwargs) -> Any:
        start_time = time.time()
        result = func(*args, **kwargs)
        end_time = time.time()
        execution_time = end_time - start_time
        
        # Store execution time in function metadata
        if not hasattr(wrapper, 'execution_times'):
            wrapper.execution_times = []
        wrapper.execution_times.append(execution_time)
        
        return result
    
    return wrapper


def validate_input(validator: Callable[[Any], bool], error_message: str = "Invalid input"):
    """
    Decorator to validate function input.
    
    Args:
        validator: Function that returns True if input is valid
        error_message: Error message for invalid input
    """
    def decorator(func: Callable) -> Callable:
        @functools.wraps(func)
        def wrapper(*args, **kwargs) -> Any:
            if not validator(*args, **kwargs):
                raise ValueError(error_message)
            return func(*args, **kwargs)
        return wrapper
    return decorator


def format_duration(seconds: float) -> str:
    """
    Format duration in seconds to human-readable string.
    
    Args:
        seconds: Duration in seconds
    
    Returns:
        Formatted duration string
    """
    if seconds < 1:
        return f"{seconds * 1000:.2f}ms"
    elif seconds < 60:
        return f"{seconds:.2f}s"
    elif seconds < 3600:
        minutes = seconds / 60
        return f"{minutes:.2f}min"
    else:
        hours = seconds / 3600
        return f"{hours:.2f}h"


def calculate_confidence(success_count: int, total_count: int) -> float:
    """
    Calculate confidence score based on success rate.
    
    Args:
        success_count: Number of successful operations
        total_count: Total number of operations
    
    Returns:
        Confidence score between 0 and 1
    """
    if total_count == 0:
        return 0.0
    
    base_confidence = success_count / total_count
    
    # Apply penalty for small sample sizes
    if total_count < 10:
        penalty = (10 - total_count) * 0.05
        base_confidence = max(0.0, base_confidence - penalty)
    
    return min(1.0, base_confidence)


class PerformanceMonitor:
    """Monitor and track agent performance metrics"""
    
    def __init__(self):
        """Initialize performance monitor"""
        self.metrics = {
            'total_tasks': 0,
            'successful_tasks': 0,
            'failed_tasks': 0,
            'total_execution_time': 0.0,
            'analysis_count': 0,
            'correction_count': 0,
            'validation_count': 0
        }
    
    def record_task_start(self):
        """Record task start"""
        self.metrics['total_tasks'] += 1
    
    def record_task_success(self, execution_time: float):
        """Record successful task completion"""
        self.metrics['successful_tasks'] += 1
        self.metrics['total_execution_time'] += execution_time
    
    def record_task_failure(self):
        """Record task failure"""
        self.metrics['failed_tasks'] += 1
    
    def record_analysis(self):
        """Record analysis operation"""
        self.metrics['analysis_count'] += 1
    
    def record_correction(self):
        """Record correction operation"""
        self.metrics['correction_count'] += 1
    
    def record_validation(self):
        """Record validation operation"""
        self.metrics['validation_count'] += 1
    
    def get_success_rate(self) -> float:
        """Calculate task success rate"""
        if self.metrics['total_tasks'] == 0:
            return 0.0
        return self.metrics['successful_tasks'] / self.metrics['total_tasks']
    
    def get_average_execution_time(self) -> float:
        """Calculate average execution time"""
        if self.metrics['successful_tasks'] == 0:
            return 0.0
        return self.metrics['total_execution_time'] / self.metrics['successful_tasks']
    
    def get_report(self) -> dict:
        """Generate performance report"""
        return {
            **self.metrics,
            'success_rate': self.get_success_rate(),
            'average_execution_time': self.get_average_execution_time(),
            'confidence': calculate_confidence(
                self.metrics['successful_tasks'],
                self.metrics['total_tasks']
            )
        }
    
    def reset(self):
        """Reset all metrics"""
        for key in self.metrics:
            if isinstance(self.metrics[key], (int, float)):
                self.metrics[key] = 0 if isinstance(self.metrics[key], int) else 0.0
