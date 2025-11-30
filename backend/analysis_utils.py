import ast
import logging
import lizard  # <--- IMPORT LIZARD

logger = logging.getLogger(__name__)

def analyze_complexity(code: str, language: str = "python"):
    """
    Parses code to estimate Cyclomatic Complexity.
    - Python: Uses 'ast' for structural depth.
    - C++ / JS: Uses 'lizard' for Cyclomatic Complexity Number (CCN).
    """
    lang = language.lower()

    # --- STRATEGY 1: Python Native (AST) ---
    if lang == "python":
        try:
            tree = ast.parse(code)
        except SyntaxError as e:
            return {
                "valid_syntax": False,
                "error": f"Line {e.lineno}: {e.msg}",
                "complexity_score": 0
            }

        complexity = 1
        loops = 0
        conditionals = 0
        
        for node in ast.walk(tree):
            # Count control flow branches
            if isinstance(node, (ast.If, ast.For, ast.While, ast.Try, ast.ExceptHandler)):
                complexity += 1
            
            # Specific counters
            if isinstance(node, (ast.For, ast.While)):
                loops += 1
            if isinstance(node, (ast.If)):
                conditionals += 1

        return {
            "valid_syntax": True,
            "complexity_score": complexity,
            "loops": loops,
            "conditionals": conditionals,
            "suggestion": "Consider refactoring." if complexity > 10 else "Clean structure."
        }

    # --- STRATEGY 2: Lizard (C++, JavaScript, etc.) ---
    # Lizard is robust for C-family languages
    try:
        # Lizard needs a filename extension to detect language correctly
        ext_map = {"cpp": ".cpp", "c": ".c", "javascript": ".js", "java": ".java"}
        fake_filename = f"snippet{ext_map.get(lang, '.cpp')}"
        
        # Analyze the string directly
        analysis = lizard.analyze_file.analyze_source_code(fake_filename, code)
        
        if not analysis.function_list:
            # Code might be in global scope (script style) or empty
            return {
                "valid_syntax": True,
                "complexity_score": 1,
                "loops": "N/A",
                "conditionals": "N/A",
                "suggestion": "Simple script or global scope detected."
            }

        # Get the maximum complexity found in any function
        max_complexity = 0
        total_nloc = 0
        
        for func in analysis.function_list:
            if func.cyclomatic_complexity > max_complexity:
                max_complexity = func.cyclomatic_complexity
            total_nloc += func.nloc

        suggestion = "Good modularity."
        if max_complexity > 10:
            suggestion = f"High Complexity ({max_complexity}). Break down your functions."

        return {
            "valid_syntax": True,
            "complexity_score": max_complexity,
            "loops": "N/A", # Lizard aggregates these into the complexity score
            "conditionals": "N/A",
            "suggestion": suggestion,
            "extra_metric": f"NLOC: {total_nloc}" # Bonus metric: Lines of Code
        }

    except Exception as e:
        logger.error(f"Lizard analysis failed: {e}")
        return {
            "valid_syntax": False, 
            "error": "Static Analysis Engine Failed",
            "complexity_score": 0
        }

def execute_in_sandbox(language: str, code: str, stdin: str = ""):
    """
    Sends code to the Piston public API for safe remote execution.
    (This function remains unchanged from your previous version)
    """
    # ... (Keep your existing execute_in_sandbox code here) ...
    # ... Copied from previous version ...
    import requests
    lang_map = {
        "python": "python",
        "javascript": "javascript",
        "cpp": "c++",
        "c": "c",
        "java": "java"
    }   
    
    target_lang = lang_map.get(language.lower())
    if not target_lang:
        return {"output": "Language not supported for execution", "error": True}

    url = "https://emkc.org/api/v2/piston/execute"
    payload = {
        "language": target_lang,
        "version": "*",
        "files": [{"content": code}],
        "stdin": stdin
    }

    try:
        response = requests.post(url, json=payload, timeout=5)
        if response.status_code == 200:
            result = response.json()
            run_stage = result.get('run', {})
            output = run_stage.get('stdout', '') + run_stage.get('stderr', '')
            return {
                "output": output.strip(),
                "is_error": bool(run_stage.get('stderr')) or run_stage.get('code') != 0
            }
    except Exception as e:
        logger.error(f"Sandbox execution failed: {e}")
    
    return {"output": "Execution timed out or failed.", "is_error": True}