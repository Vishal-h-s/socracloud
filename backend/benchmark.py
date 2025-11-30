import time
import csv
import os
from functools import wraps
from datetime import datetime

BENCHMARK_FILE = "benchmark_logs.csv"

def init_benchmark():
    """Creates the CSV file with headers if it doesn't exist."""
    if not os.path.exists(BENCHMARK_FILE):
        with open(BENCHMARK_FILE, mode='w', newline='') as file:
            writer = csv.writer(file)
            # These headers are the axes for your report graphs
            writer.writerow([
                "Timestamp", 
                "Model_Type",      # Local vs Cloud
                "Operation",       # RAG or Analysis
                "Input_Length",    # Character count
                "Complexity_Score",# From your AST
                "Execution_Time_Sec", 
                "Success"
            ])

def measure_performance(model_type="unknown", operation="task"):
    """
    Decorator to measure execution time and log to CSV.
    Usage: @measure_performance(model_type="Local", operation="Analysis")
    """
    def decorator(func):
        @wraps(func)
        async def wrapper(*args, **kwargs):
            start_time = time.time()
            success = True
            result = None
            input_len = 0
            complexity = 0
            
            # Try to grab input length from arguments (heuristically)
            try:
                if args and hasattr(args[0], 'code'):
                    input_len = len(args[0].code)
            except:
                pass

            try:
                result = await func(*args, **kwargs)
                
                # Extract complexity from result if available
                if result and hasattr(result, 'complexity_analysis') and result.complexity_analysis:
                    complexity = result.complexity_analysis.get('complexity_score', 0)
                    
            except Exception as e:
                success = False
                raise e
            finally:
                end_time = time.time()
                duration = round(end_time - start_time, 4)
                
                # Determine model type dynamically if possible, else use default
                current_model = os.getenv("LLM_MODE", model_type)

                with open(BENCHMARK_FILE, mode='a', newline='') as file:
                    writer = csv.writer(file)
                    writer.writerow([
                        datetime.now().isoformat(),
                        current_model,
                        operation,
                        input_len,
                        complexity,
                        duration,
                        success
                    ])
            return result
        return wrapper
    return decorator