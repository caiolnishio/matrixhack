"""
Test suite for MatrixHack Automated Agent

Tests for core functionality, quality assurance, and performance.
"""

import sys
import os

# Add parent directory to path for imports
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from agent import AutomatedAgent, Task, AnalysisResult, TaskStatus
from config import AgentConfig, ConfigManager
from utils import retry, timer, calculate_confidence, PerformanceMonitor, format_duration


def test_agent_initialization():
    """Test agent initialization"""
    print("Testing agent initialization...")
    agent = AutomatedAgent(name="TestAgent")
    assert agent.name == "TestAgent"
    assert len(agent.tasks) == 0
    assert len(agent.validators) == 0
    assert len(agent.correctors) == 0
    print("✓ Agent initialization passed")


def test_task_creation():
    """Test task creation"""
    print("Testing task creation...")
    agent = AutomatedAgent()
    
    task = agent.create_task("test1", "Test task", priority=2, key="value")
    assert task.id == "test1"
    assert task.description == "Test task"
    assert task.priority == 2
    assert task.metadata["key"] == "value"
    assert task.status == TaskStatus.PENDING
    print("✓ Task creation passed")


def test_validator_registration():
    """Test validator registration"""
    print("Testing validator registration...")
    agent = AutomatedAgent()
    
    def test_validator(task: Task) -> AnalysisResult:
        return AnalysisResult(is_valid=True)
    
    agent.register_validator(test_validator)
    assert len(agent.validators) == 1
    print("✓ Validator registration passed")


def test_corrector_registration():
    """Test corrector registration"""
    print("Testing corrector registration...")
    agent = AutomatedAgent()
    
    def test_corrector(task: Task, analysis: AnalysisResult) -> Task:
        return task
    
    agent.register_corrector(test_corrector)
    assert len(agent.correctors) == 1
    print("✓ Corrector registration passed")


def test_task_analysis():
    """Test task analysis"""
    print("Testing task analysis...")
    agent = AutomatedAgent()
    
    def validator_pass(task: Task) -> AnalysisResult:
        return AnalysisResult(is_valid=True, confidence=0.95)
    
    def validator_fail(task: Task) -> AnalysisResult:
        return AnalysisResult(
            is_valid=False,
            issues=["Test issue"],
            suggestions=["Test suggestion"]
        )
    
    agent.register_validator(validator_pass)
    task = agent.create_task("test", "Test analysis")
    
    result = agent.analyze_task(task)
    assert result.is_valid is True
    assert result.confidence == 0.95
    
    # Test with failing validator
    agent.register_validator(validator_fail)
    result = agent.analyze_task(task)
    assert result.is_valid is False
    assert len(result.issues) == 1
    print("✓ Task analysis passed")


def test_task_correction():
    """Test task correction"""
    print("Testing task correction...")
    agent = AutomatedAgent()
    
    def corrector(task: Task, analysis: AnalysisResult) -> Task:
        task.metadata['corrected'] = True
        return task
    
    agent.register_corrector(corrector)
    task = agent.create_task("test", "Test correction")
    analysis = AnalysisResult(is_valid=False, issues=["Test"])
    
    corrected = agent.correct_task(task, analysis)
    assert corrected.metadata.get('corrected') is True
    print("✓ Task correction passed")


def test_task_execution():
    """Test task execution"""
    print("Testing task execution...")
    agent = AutomatedAgent()
    
    def executor(task: Task) -> str:
        return f"Executed: {task.description}"
    
    task = agent.create_task("test", "Test execution")
    result_task = agent.execute_task(task, executor)
    
    assert result_task.result == "Executed: Test execution"
    assert result_task.status == TaskStatus.PROCESSING
    print("✓ Task execution passed")


def test_result_validation():
    """Test result validation"""
    print("Testing result validation...")
    agent = AutomatedAgent()
    
    def validator(task: Task) -> AnalysisResult:
        return AnalysisResult(is_valid=True)
    
    agent.register_validator(validator)
    
    # Valid task
    task = agent.create_task("test", "Test validation")
    task.result = "Some result"
    assert agent.validate_result(task) is True
    
    # Invalid task (no result with errors)
    task2 = agent.create_task("test2", "Test validation fail")
    task2.errors.append("Error occurred")
    assert agent.validate_result(task2) is False
    print("✓ Result validation passed")


def test_complete_process():
    """Test complete processing pipeline"""
    print("Testing complete processing pipeline...")
    agent = AutomatedAgent()
    
    def validator(task: Task) -> AnalysisResult:
        if len(task.description) < 5:
            return AnalysisResult(
                is_valid=False,
                issues=["Description too short"]
            )
        return AnalysisResult(is_valid=True)
    
    def corrector(task: Task, analysis: AnalysisResult) -> Task:
        if "Description too short" in analysis.issues:
            task.description += " (expanded)"
        return task
    
    def executor(task: Task) -> dict:
        return {"processed": True, "description": task.description}
    
    agent.register_validator(validator)
    agent.register_corrector(corrector)
    
    # Task with short description (should be auto-corrected)
    agent.create_task("test", "Hi")
    result = agent.process("test", executor)
    
    assert result.status == TaskStatus.COMPLETED
    assert "(expanded)" in result.description
    assert result.result["processed"] is True
    print("✓ Complete process passed")


def test_statistics():
    """Test agent statistics"""
    print("Testing agent statistics...")
    agent = AutomatedAgent()
    
    def simple_executor(task: Task) -> str:
        return "done"
    
    # Create and complete some tasks
    for i in range(5):
        task_id = f"task{i}"
        agent.create_task(task_id, f"Task {i}")
        if i < 3:
            result = agent.process(task_id, simple_executor)
    
    stats = agent.get_statistics()
    assert stats['total'] == 5
    assert stats['completed'] == 3
    assert stats['pending'] == 2
    assert stats['success_rate'] == 0.6
    print("✓ Statistics passed")


def test_config_creation():
    """Test configuration creation"""
    print("Testing configuration creation...")
    config = AgentConfig(name="TestAgent", log_level="DEBUG")
    assert config.name == "TestAgent"
    assert config.log_level == "DEBUG"
    assert config.auto_correct is True
    print("✓ Configuration creation passed")


def test_config_validation():
    """Test configuration validation"""
    print("Testing configuration validation...")
    manager = ConfigManager()
    assert manager.validate() is True
    
    # Test invalid configuration
    manager.config.max_retries = -1
    try:
        manager.validate()
        assert False, "Should have raised ValueError"
    except ValueError:
        pass
    
    manager.config.max_retries = 3
    assert manager.validate() is True
    print("✓ Configuration validation passed")


def test_performance_monitor():
    """Test performance monitoring"""
    print("Testing performance monitoring...")
    monitor = PerformanceMonitor()
    
    monitor.record_task_start()
    monitor.record_task_success(1.5)
    monitor.record_task_start()
    monitor.record_task_failure()
    
    assert monitor.get_success_rate() == 0.5
    assert monitor.get_average_execution_time() == 1.5
    
    report = monitor.get_report()
    assert report['total_tasks'] == 2
    assert report['successful_tasks'] == 1
    assert report['failed_tasks'] == 1
    print("✓ Performance monitoring passed")


def test_calculate_confidence():
    """Test confidence calculation"""
    print("Testing confidence calculation...")
    
    # Perfect success
    conf = calculate_confidence(10, 10)
    assert conf == 1.0
    
    # 50% success
    conf = calculate_confidence(5, 10)
    assert conf == 0.5
    
    # Small sample penalty
    conf = calculate_confidence(3, 3)
    assert conf < 1.0  # Should have penalty
    
    # Empty set
    conf = calculate_confidence(0, 0)
    assert conf == 0.0
    print("✓ Confidence calculation passed")


def test_format_duration():
    """Test duration formatting"""
    print("Testing duration formatting...")
    
    assert "ms" in format_duration(0.5)
    assert "s" in format_duration(5.0)
    assert "min" in format_duration(120.0)
    assert "h" in format_duration(7200.0)
    print("✓ Duration formatting passed")


def test_retry_decorator():
    """Test retry decorator"""
    print("Testing retry decorator...")
    
    attempts = {'count': 0}
    
    @retry(max_attempts=3, delay=0.01)
    def failing_function():
        attempts['count'] += 1
        if attempts['count'] < 3:
            raise ValueError("Not yet")
        return "Success"
    
    result = failing_function()
    assert result == "Success"
    assert attempts['count'] == 3
    print("✓ Retry decorator passed")


def test_timer_decorator():
    """Test timer decorator"""
    print("Testing timer decorator...")
    
    @timer
    def timed_function():
        return "done"
    
    result = timed_function()
    assert result == "done"
    assert hasattr(timed_function, 'execution_times')
    assert len(timed_function.execution_times) == 1
    print("✓ Timer decorator passed")


def run_all_tests():
    """Run all tests"""
    print("\n" + "=" * 60)
    print("MatrixHack Automated Agent - Test Suite")
    print("=" * 60 + "\n")
    
    tests = [
        test_agent_initialization,
        test_task_creation,
        test_validator_registration,
        test_corrector_registration,
        test_task_analysis,
        test_task_correction,
        test_task_execution,
        test_result_validation,
        test_complete_process,
        test_statistics,
        test_config_creation,
        test_config_validation,
        test_performance_monitor,
        test_calculate_confidence,
        test_format_duration,
        test_retry_decorator,
        test_timer_decorator,
    ]
    
    passed = 0
    failed = 0
    
    for test in tests:
        try:
            test()
            passed += 1
        except AssertionError as e:
            print(f"✗ {test.__name__} failed: {str(e)}")
            failed += 1
        except Exception as e:
            print(f"✗ {test.__name__} error: {str(e)}")
            failed += 1
    
    print("\n" + "=" * 60)
    print(f"Test Results: {passed} passed, {failed} failed")
    print("=" * 60)
    
    return failed == 0


if __name__ == "__main__":
    success = run_all_tests()
    sys.exit(0 if success else 1)
