"""
Example usage of MatrixHack Automated Agent

This module demonstrates various use cases for the automated agent system.
"""

from agent import AutomatedAgent, Task, AnalysisResult, TaskStatus
from config import AgentConfig, ConfigManager
from utils import retry, timer, PerformanceMonitor
import logging


def example_data_processing():
    """Example: Data processing with validation and correction"""
    print("\n=== Example 1: Data Processing with Quality Assurance ===\n")
    
    # Create agent with custom configuration
    config = AgentConfig(
        name="DataProcessingAgent",
        log_level="INFO",
        auto_correct=True,
        quality_threshold=0.9
    )
    
    agent = AutomatedAgent(name=config.name, log_level=logging.INFO)
    
    # Define validator for data quality
    def validate_data_quality(task: Task) -> AnalysisResult:
        """Ensure data meets quality standards"""
        data = task.metadata.get('data', [])
        
        if not data:
            return AnalysisResult(
                is_valid=False,
                issues=["No data provided"],
                suggestions=["Add data to task metadata"]
            )
        
        if len(data) < 5:
            return AnalysisResult(
                is_valid=False,
                issues=["Insufficient data samples"],
                suggestions=["Collect more data samples"],
                confidence=0.7
            )
        
        return AnalysisResult(is_valid=True, confidence=0.95)
    
    # Define corrector
    def correct_data(task: Task, analysis: AnalysisResult) -> Task:
        """Auto-correct data issues"""
        if "No data provided" in analysis.issues:
            task.metadata['data'] = [1, 2, 3, 4, 5]  # Default data
        
        if "Insufficient data samples" in analysis.issues:
            current_data = task.metadata.get('data', [])
            # Expand data with interpolation
            while len(current_data) < 5:
                current_data.append(current_data[-1] if current_data else 0)
            task.metadata['data'] = current_data
        
        return task
    
    # Define executor
    def process_data(task: Task) -> dict:
        """Process the data"""
        data = task.metadata.get('data', [])
        return {
            'sum': sum(data),
            'average': sum(data) / len(data) if data else 0,
            'count': len(data),
            'processed': True
        }
    
    # Register components
    agent.register_validator(validate_data_quality)
    agent.register_corrector(correct_data)
    
    # Create tasks with different data quality
    agent.create_task("task1", "Process complete dataset", data=[10, 20, 30, 40, 50])
    agent.create_task("task2", "Process incomplete dataset", data=[5, 10])
    agent.create_task("task3", "Process empty dataset")
    
    # Process tasks
    results = []
    for task_id in ["task1", "task2", "task3"]:
        result = agent.process(task_id, process_data)
        results.append(result)
        print(f"\nTask {task_id}:")
        print(f"  Status: {result.status.value}")
        print(f"  Result: {result.result}")
        if result.errors:
            print(f"  Errors: {result.errors}")
    
    # Display statistics
    print("\n" + agent.export_report())


def example_text_analysis():
    """Example: Text analysis with professional quality checks"""
    print("\n\n=== Example 2: Text Analysis with Quality Assurance ===\n")
    
    agent = AutomatedAgent(name="TextAnalysisAgent")
    
    # Validator for text quality
    def validate_text(task: Task) -> AnalysisResult:
        """Validate text content"""
        text = task.metadata.get('text', '')
        issues = []
        suggestions = []
        
        if not text:
            issues.append("No text provided")
            suggestions.append("Add text to analyze")
        elif len(text) < 20:
            issues.append("Text too short for meaningful analysis")
            suggestions.append("Provide longer text (minimum 20 characters)")
        
        if text and not any(c.isalpha() for c in text):
            issues.append("Text contains no alphabetic characters")
            suggestions.append("Provide text with alphabetic content")
        
        confidence = 1.0 - (len(issues) * 0.3)
        return AnalysisResult(
            is_valid=len(issues) == 0,
            issues=issues,
            suggestions=suggestions,
            confidence=max(0.0, confidence)
        )
    
    # Corrector for text
    def correct_text(task: Task, analysis: AnalysisResult) -> Task:
        """Apply automatic corrections"""
        if "No text provided" in analysis.issues:
            task.metadata['text'] = "Default sample text for analysis purposes."
        
        return task
    
    # Executor for text analysis
    @timer
    def analyze_text(task: Task) -> dict:
        """Analyze text and return statistics"""
        text = task.metadata.get('text', '')
        
        words = text.split()
        chars = len(text)
        words_count = len(words)
        
        return {
            'character_count': chars,
            'word_count': words_count,
            'average_word_length': chars / words_count if words_count > 0 else 0,
            'analysis_complete': True
        }
    
    # Register components
    agent.register_validator(validate_text)
    agent.register_corrector(correct_text)
    
    # Create tasks
    agent.create_task(
        "analysis1",
        "Analyze product review",
        text="This product exceeded my expectations. The quality is outstanding and delivery was fast."
    )
    agent.create_task(
        "analysis2",
        "Analyze short text",
        text="Good"
    )
    agent.create_task(
        "analysis3",
        "Analyze empty text"
    )
    
    # Process all tasks
    for task_id in ["analysis1", "analysis2", "analysis3"]:
        result = agent.process(task_id, analyze_text)
        print(f"\nTask {task_id}:")
        print(f"  Status: {result.status.value}")
        print(f"  Result: {result.result}")
    
    print("\n" + agent.export_report())


def example_with_monitoring():
    """Example: Agent with performance monitoring"""
    print("\n\n=== Example 3: Performance Monitoring ===\n")
    
    monitor = PerformanceMonitor()
    agent = AutomatedAgent(name="MonitoredAgent")
    
    # Simple validator
    def basic_validator(task: Task) -> AnalysisResult:
        return AnalysisResult(is_valid=True, confidence=0.95)
    
    # Simple executor with monitoring
    def monitored_executor(task: Task) -> str:
        monitor.record_task_start()
        try:
            result = f"Processed: {task.description}"
            monitor.record_task_success(0.1)  # Simulated execution time
            return result
        except Exception:
            monitor.record_task_failure()
            raise
    
    agent.register_validator(basic_validator)
    
    # Process multiple tasks
    for i in range(10):
        task_id = f"task_{i}"
        agent.create_task(task_id, f"Task number {i}", priority=i % 3)
        agent.process(task_id, monitored_executor)
        monitor.record_analysis()
        monitor.record_validation()
    
    # Display performance report
    print("Performance Report:")
    report = monitor.get_report()
    for key, value in report.items():
        if isinstance(value, float):
            print(f"  {key}: {value:.4f}")
        else:
            print(f"  {key}: {value}")
    
    print("\nAgent Statistics:")
    stats = agent.get_statistics()
    for key, value in stats.items():
        if isinstance(value, float):
            print(f"  {key}: {value:.4f}")
        else:
            print(f"  {key}: {value}")


def example_with_retry():
    """Example: Using retry mechanism for resilience"""
    print("\n\n=== Example 4: Resilient Processing with Retry ===\n")
    
    agent = AutomatedAgent(name="ResilientAgent")
    
    # Validator
    def validate_task(task: Task) -> AnalysisResult:
        return AnalysisResult(is_valid=True)
    
    # Executor with retry logic
    attempt_count = {'value': 0}
    
    @retry(max_attempts=3, delay=0.1, logger=agent.logger)
    def unreliable_executor(task: Task) -> str:
        """Simulates an unreliable operation that succeeds after retries"""
        attempt_count['value'] += 1
        
        # Fail first 2 attempts, succeed on 3rd
        if attempt_count['value'] < 3:
            raise RuntimeError(f"Simulated failure (attempt {attempt_count['value']})")
        
        return f"Success after {attempt_count['value']} attempts"
    
    agent.register_validator(validate_task)
    
    # Create and process task
    agent.create_task("resilient_task", "Task with retry mechanism")
    result = agent.process("resilient_task", unreliable_executor)
    
    print(f"Task Status: {result.status.value}")
    print(f"Task Result: {result.result}")
    print(f"Total Attempts: {attempt_count['value']}")


def main():
    """Run all examples"""
    print("=" * 60)
    print("MatrixHack Automated Agent - Comprehensive Examples")
    print("Demonstrating superior performance, quality, and professionalism")
    print("=" * 60)
    
    example_data_processing()
    example_text_analysis()
    example_with_monitoring()
    example_with_retry()
    
    print("\n" + "=" * 60)
    print("All examples completed successfully!")
    print("=" * 60)


if __name__ == "__main__":
    main()
