import os
import sys
import json
import logging
import re
from pathlib import Path
from git import Repo, GitCommandError
from collections import defaultdict

# Configure logging
logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(levelname)s - %(message)s')
logger = logging.getLogger(__name__)

# Base directory for all cloned data
DATA_DIR = Path("data")

# Regex to clean up names
NAME_REGEX = re.compile(r"^\d+[\.\-_](.*)")
STRIVER_STEP_REGEX = re.compile(r"Step (\d+[\.\d]*).*", re.IGNORECASE)

# --- 1. Git Clone Utility ----------------------------------------------------
# (This function is correct, no changes needed)
def clone_repo(repo_url: str, target_path: Path) -> bool:
    """Clone a Git repository if not already cloned."""
    try:
        if not target_path.is_dir():
            logger.info(f"Cloning {repo_url} into {target_path}...")
            Repo.clone_from(repo_url, target_path)
            logger.info(f"Clone successful: {repo_url}")
        else:
            logger.info(f"Repository {target_path.name} already exists. Skipping clone.")
        return True
    except GitCommandError as e:
        logger.error(f"Failed to clone {repo_url}: {e}")
        return False
    except Exception as e:
        logger.error(f"An unexpected error occurred during clone {repo_url}: {e}")
        return False

# --- 2. Specific Parsers for Each Repo Structure -----------------------------
# (All parser functions - parse_sde_prep_repo, parse_striver_a2z_repo,
#  parse_js_algorithms_repo, parse_acm_notebook_repo - are correct.
#  No changes needed to any of them.)
def parse_sde_prep_repo(content_path: Path, source_name: str) -> list[dict]:
    """
    Parser for 'arindal1/SDE-DSA-SD-Prep'
    Structure: Topic/Difficulty/Problem/files.(md|cpp)
    """
    logger.info(f"Starting parse for '{source_name}' at {content_path}...")
    knowledge_base = []
    problems = defaultdict(dict)

    if not content_path.is_dir():
        logger.error(f"Content path not found for {source_name}: {content_path}")
        return []

    # 1. Glob for .md and .cpp files
    for md_file in content_path.rglob("*.md"):
        parts = md_file.parts
        if ".git" in parts or ".vscode" in parts or md_file.name.lower() == "readme.md":
            continue
        key = str(md_file.with_suffix(''))
        problems[key]["md_path"] = md_file
        problems[key]["path_parts"] = md_file.relative_to(content_path).parts

    for cpp_file in content_path.rglob("*.cpp"):
        parts = cpp_file.parts
        if ".git" in parts or ".vscode" in parts:
            continue
        key = str(cpp_file.with_suffix(''))
        problems[key]["cpp_path"] = cpp_file
        if "path_parts" not in problems[key]:
            problems[key]["path_parts"] = cpp_file.relative_to(content_path).parts

    # 2. Process collected files
    for key, data in problems.items():
        path_parts = data.get("path_parts", [])
        if not path_parts or len(path_parts) < 2:
            continue

        md_path = data.get("md_path")
        cpp_path = data.get("cpp_path")
        
        problem_title_raw = Path(key).name
        title_match = NAME_REGEX.match(problem_title_raw)
        problem_title = (title_match.group(1) if title_match else problem_title_raw).replace("_", " ")

        topic_raw = path_parts[0]
        topic_match = NAME_REGEX.match(topic_raw)
        topic = topic_match.group(1) if topic_match else topic_raw

        difficulty_raw = path_parts[1]
        difficulty_match = NAME_REGEX.match(difficulty_raw)
        difficulty = difficulty_match.group(1) if difficulty_match else difficulty_raw

        if difficulty.lower() not in ["easy", "medium", "hard"]:
            topic = f"{topic} - {difficulty}"
            difficulty = "Unknown"

        explanation = md_path.read_text(encoding="utf-8") if md_path else ""
        solution_code = cpp_path.read_text(encoding="utf-8") if cpp_path else ""

        if explanation or solution_code:
            kb_entry = {
                "id": f"{source_name}_{topic}_{problem_title}",
                "problem_title": problem_title,
                "problem_description": next((line for line in explanation.splitlines() if line.strip()), ""),
                "explanation": explanation,
                "solution": {"language": "cpp", "code": solution_code},
                "metadata": {
                    "source_type": "git_repository",
                    "source_name": source_name,
                    "topic": topic,
                    "difficulty": difficulty,
                    "language": "cpp"
                }
            }
            knowledge_base.append(kb_entry)
            
    logger.info(f"Successfully parsed {len(knowledge_base)} documents from {source_name}.")
    return knowledge_base

def parse_striver_a2z_repo(content_path: Path, source_name: str, lang: str) -> list[dict]:
    """
    Parser for 'Codensity30' (C++) and 'dhruv-yadav-nitj' (Python)
    Structure: "Step X - Topic/ProblemName.ext"
    """
    logger.info(f"Starting parse for '{source_name}' at {content_path}...")
    knowledge_base = []
    
    if not content_path.is_dir():
        logger.error(f"Content path not found for {source_name}: {content_path}")
        return []
        
    ext = ".cpp" if lang == "cpp" else ".py"
    
    for file_path in content_path.rglob(f"*{ext}"):
        parts = file_path.relative_to(content_path).parts
        if not parts or ".git" in parts or ".vscode" in parts:
            continue

        problem_title_raw = file_path.stem
        title_match = NAME_REGEX.match(problem_title_raw)
        problem_title = (title_match.group(1) if title_match else problem_title_raw).replace("_", " ")

        topic = "Unknown"
        if len(parts) > 1:
            topic_raw = parts[0]
            step_match = STRIVER_STEP_REGEX.match(topic_raw)
            if step_match:
                step = step_match.group(1)
                topic_name = topic_raw.split('-', 1)[-1].strip()
                topic = f"Step {step} - {topic_name}"
            else:
                topic = topic_raw

        try:
            solution_code = file_path.read_text(encoding="utf-8")
        except Exception as e:
            logger.warning(f"Could not read {file_path}: {e}")
            continue

        if solution_code:
            kb_entry = {
                "id": f"{source_name}_{topic}_{problem_title}",
                "problem_title": problem_title,
                "problem_description": f"Solution for {problem_title}",
                "explanation": f"This document contains the {lang} solution for the problem: {problem_title}, from the topic: {topic}.",
                "solution": {"language": lang, "code": solution_code},
                "metadata": {
                    "source_type": "git_repository",
                    "source_name": source_name,
                    "topic": topic,
                    "difficulty": "Unknown",
                    "language": lang
                }
            }
            knowledge_base.append(kb_entry)

    logger.info(f"Successfully parsed {len(knowledge_base)} documents from {source_name}.")
    return knowledge_base

def parse_js_algorithms_repo(content_path: Path, source_name: str) -> list[dict]:
    """
    Parser for 'trekhleb/javascript-algorithms'
    Structure: src/data-structures_or_algorithms/topic/ProblemName.js
    Explanation is in a README.md file in the same folder.
    """
    logger.info(f"Starting parse for '{source_name}' at {content_path}...")
    knowledge_base = []
    
    if not content_path.is_dir():
        logger.error(f"Content path not found for {source_name}: {content_path}")
        return []

    # Look for JS files inside src/algorithms or src/data-structures
    search_paths = [content_path / "src" / "algorithms", content_path / "src" / "data-structures"]
    
    for search_path in search_paths:
        for file_path in search_path.rglob("*.js"):
            if file_path.name.endswith(".test.js") or "__tests__" in file_path.parts:
                continue

            problem_title = file_path.stem.replace("_", " ")
            parent_dir = file_path.parent
            topic = parent_dir.name
            
            explanation = ""
            readme_path = parent_dir / "README.md"
            if readme_path.exists():
                try:
                    explanation = readme_path.read_text(encoding="utf-8")
                except Exception as e:
                    logger.warning(f"Could not read {readme_path}: {e}")

            try:
                solution_code = file_path.read_text(encoding="utf-8")
            except Exception as e:
                logger.warning(f"Could not read {file_path}: {e}")
                continue
                
            kb_entry = {
                "id": f"{source_name}_{topic}_{problem_title}",
                "problem_title": problem_title,
                "problem_description": next((line for line in explanation.splitlines() if line.strip()), ""),
                "explanation": explanation,
                "solution": {"language": "javascript", "code": solution_code},
                "metadata": {
                    "source_type": "git_repository",
                    "source_name": source_name,
                    "topic": topic,
                    "difficulty": "Unknown",
                    "language": "javascript"
                }
            }
            knowledge_base.append(kb_entry)

    logger.info(f"Successfully parsed {len(knowledge_base)} documents from {source_name}.")
    return knowledge_base

def parse_acm_notebook_repo(content_path: Path, source_name: str) -> list[dict]:
    """
    Parser for 'ngthanhtrung23/ACM_Notebook_new'
    Structure: Topic/ProblemName.cpp (and sometimes .tex)
    """
    logger.info(f"Starting parse for '{source_name}' at {content_path}...")
    knowledge_base = []
    problems = defaultdict(dict)

    if not content_path.is_dir():
        logger.error(f"Content path not found for {source_name}: {content_path}")
        return []

    # 1. Glob for .cpp and .tex files
    for file_path in content_path.rglob("*.cpp"):
        if ".git" in file_path.parts: continue
        key = str(file_path.with_suffix(''))
        problems[key]["cpp_path"] = file_path
        problems[key]["path_parts"] = file_path.relative_to(content_path).parts

    for file_path in content_path.rglob("*.tex"):
        if ".git" in file_path.parts: continue
        key = str(file_path.with_suffix(''))
        problems[key]["tex_path"] = file_path
        if "path_parts" not in problems[key]:
            problems[key]["path_parts"] = file_path.relative_to(content_path).parts

    # 2. Process collected files
    for key, data in problems.items():
        path_parts = data.get("path_parts", [])
        if not path_parts: # Skip files at the very root
            continue

        problem_title = Path(key).stem.replace("_", " ")
        # This logic correctly handles root files vs. sub-folder files
        topic = path_parts[0] if len(path_parts) > 1 else "Root"
        
        cpp_path = data.get("cpp_path")
        tex_path = data.get("tex_path")
        
        solution_code = cpp_path.read_text(encoding="utf-8", errors="ignore") if cpp_path else ""
        explanation = tex_path.read_text(encoding="utf-8", errors="ignore") if tex_path else "" # Raw LaTeX

        if solution_code or explanation:
            kb_entry = {
                "id": f"{source_name}_{topic}_{problem_title}",
                "problem_title": problem_title,
                "problem_description": f"Competitive programming solution for {problem_title} from {topic}",
                "explanation": explanation, # Will be raw .tex content
                "solution": {"language": "cpp", "code": solution_code},
                "metadata": {
                    "source_type": "git_repository",
                    "source_name": source_name,
                    "topic": topic,
                    "difficulty": "Competitive",
                    "language": "cpp"
                }
            }
            knowledge_base.append(kb_entry)

    logger.info(f"Successfully parsed {len(knowledge_base)} documents from {source_name}.")
    return knowledge_base


# --- 3. Main Ingestion Pipeline ----------------------------------------------

REPOS_TO_INGEST = [
    {
        "name": "SDE-DSA-SD-Prep",
        "url": "https://github.com/arindal1/SDE-DSA-SD-Prep.git",
        "parser_func": parse_sde_prep_repo,
        "parser_args": {}
    },
    {
        "name": "Strivers-A2Z-DSA-Sheet-C++",
        "url": "https://github.com/Codensity30/Strivers-A2Z-DSA-Sheet.git",
        "parser_func": parse_striver_a2z_repo,
        "parser_args": {"lang": "cpp"}
    },
    {
        "name": "striver-a2z-dsa-Python",
        "url": "https://github.com/dhruv-yadav-nitj/striver-a2z-dsa.git",
        "parser_func": parse_striver_a2z_repo,
        "parser_args": {"lang": "python"}
    },
    {
        "name": "javascript-algorithms",
        "url": "https://github.com/trekhleb/javascript-algorithms.git",
        "parser_func": parse_js_algorithms_repo,
        "parser_args": {}
    },
    {
        "name": "ACM_Notebook_new",
        "url": "https://github.com/ngthanhtrung23/ACM_Notebook_new.git",
        "parser_func": parse_acm_notebook_repo,
        "parser_args": {}
    },
]

def ingest():
    """Main function to clone all repos and parse them into a knowledge base."""
    DATA_DIR.mkdir(exist_ok=True)
    all_documents = []

    # 1. Clone all repositories
    for repo in REPOS_TO_INGEST:
        logger.info(f"--- Processing Repo: {repo['name']} ---")
        clone_path = DATA_DIR / repo['name']
        
        # --- THIS IS THE FIX ---
        # The content_path is ALWAYS the clone_path.
        # The individual parsers know how to handle their own
        # internal structures (like /src).
        repo['content_path'] = clone_path
        # --- NO MORE FAULTY 'if' BLOCKS ---

        if clone_repo(repo['url'], clone_path):
            # 2. Parse the repo using its specific parser
            try:
                parser = repo['parser_func']
                args = repo.get('parser_args', {})
                documents = parser(
                    content_path=repo['content_path'], 
                    source_name=repo['name'], 
                    **args
                )
                all_documents.extend(documents)
            except Exception as e:
                logger.error(f"Failed to parse {repo['name']}: {e}", exc_info=True)
        else:
            logger.error(f"Skipping parsing for {repo['name']} due to clone failure.")

    # 3. Write the combined knowledge base to a single JSON file
    output_path = "knowledge_base.json"
    try:
        with open(output_path, 'w', encoding='utf-8') as f:
            json.dump(all_documents, f, indent=2)
        logger.info(f"--- KNOWLEDGE BASE CREATED ---")
        logger.info(f"Total documents ingested: {len(all_documents)}")
        logger.info(f"Knowledge base saved successfully at {output_path}")
    except Exception as e:
        logger.error(f"Failed to write knowledge base to {output_path}: {e}")
        sys.exit(1)

if __name__ == "__main__":
    ingest()