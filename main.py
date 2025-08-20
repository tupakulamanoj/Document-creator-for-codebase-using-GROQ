import os
from pathlib import Path
from typing import List, Dict
from dotenv import load_dotenv

# Load environment variables first
load_dotenv()

# Import ChatGroq - you'll need to install it: pip install chatgroq
try:
    from groq import Groq
except ImportError:
    print("Error: groq package not installed. Run: pip install groq")
    exit(1)

def get_codebase_files(root_dir: str, extensions: List[str] = ['.py', '.js', '.ts', '.java', '.c', '.cpp', '.h']) -> List[Path]:
    """Recursively finds all files in root_dir with the given extensions."""
    code_files = []
    for ext in extensions:
        code_files.extend(Path(root_dir).rglob(f'*{ext}'))
    return code_files

def read_file_contents(file_path: Path) -> str:
    """Reads the contents of a file and returns it as a string."""
    try:
        with open(file_path, 'r', encoding='utf-8') as f:
            return f.read()
    except Exception as e:
        print(f"Error reading file {file_path}: {e}")
        return ""

def chunk_code_by_function(file_content: str, file_extension: str) -> List[Dict]:
    """A simple chunker that tries to split code into functions/classes."""
    chunks = []
    lines = file_content.split('\n')
    current_chunk = []
    in_function = False

    for line in lines:
        if line.strip().startswith(('def ', 'class ', 'function ', 'func ', 'pub fn ')) and not in_function:
            if current_chunk:
                chunks.append({"code": "\n".join(current_chunk), "type": "module_context"})
            current_chunk = [line]
            in_function = True
        elif in_function and line.strip() == '' and current_chunk and current_chunk[-1].strip() == '}':
            current_chunk.append(line)
            chunks.append({"code": "\n".join(current_chunk), "type": "function"})
            current_chunk = []
            in_function = False
        else:
            current_chunk.append(line)

    if current_chunk:
        chunks.append({"code": "\n".join(current_chunk), "type": "module_context" if not in_function else "function"})
    return chunks

class DocumentationAgent:
    def __init__(self, model="deepseek-r1-distill-llama-70b"):
        # Initialize official Groq client
        self.client = Groq(api_key=os.getenv('GROQ_API_KEY'))
        self.model = model

    def generate_documentation(self, code_chunk: str, context: str = "") -> str:
        """Sends a code chunk to the Groq/DeepSeek LLM and asks for documentation."""
        
        prompt = f"""
        You are an expert software engineer and technical writer. Your task is to create clear, concise, and comprehensive documentation for the following code.

        {context}

        Code to document:
        ```
        {code_chunk}
        ```

        Please provide documentation that includes:
        1. A brief one-sentence summary of what this code does.
        2. A detailed description of its purpose and functionality.
        3. For functions: descriptions of each parameter, the return value, and any exceptions raised.
        4. For classes: descriptions of its attributes and methods.
        5. If the code is complex, explain the algorithm or logic flow in simple steps.
        6. End with a '###' marker.

        Write the documentation in markdown format.
        """

        try:
            response = self.client.chat.completions.create(
                model=self.model,
                messages=[
                    {"role": "system", "content": "You are a helpful documentation assistant."},
                    {"role": "user", "content": prompt}
                ],
                temperature=0.1
            )
            return response.choices[0].message.content
        except Exception as e:
            print(f"Error calling Groq API: {e}")
            return f"# Documentation Generation Failed for chunk\n\n```{code_chunk}```"

    def generate_overview(self, file_paths: List[Path]) -> str:
        """Generates a high-level overview of the project using Groq/DeepSeek."""
        prompt = f"""
        Based on the following list of file paths from a codebase, generate a high-level overview of the project's structure and purpose.

        File Paths:
        {[str(p) for p in file_paths]}

        Please provide a guess about:
        1. What kind of project this is (e.g., web backend, data analysis script, CLI tool, library).
        2. The main technology stack (languages, frameworks hinted at by the paths).
        3. The overall architecture or module structure based on the directory layout.

        Remember: This is only based on file paths, so it will be speculative. Write the overview in markdown format.
        """

        try:
            response = self.client.chat.completions.create(
                model=self.model,
                messages=[
                    {"role": "system", "content": "You are an expert software architect."},
                    {"role": "user", "content": prompt}
                ],
                temperature=0.1
            )
            return response.choices[0].message.content
        except Exception as e:
            print(f"Error generating overview: {e}")
            return "# Project Overview\n\n*Overview generation failed due to API error.*"


def main(root_directory: str, output_file: str = "GENERATED_DOCUMENTATION.md"):
    # 1. Get all files
    files = get_codebase_files(root_directory)
    print(f"Found {len(files)} code files")

    # 2. Initialize the agent
    doc_agent = DocumentationAgent()

    # 3. Create output document
    with open(output_file, 'w', encoding='utf-8') as doc_file:
        # 4. Write a project overview
        print("Generating project overview...")
        overview = doc_agent.generate_overview(files)
        doc_file.write(overview)
        doc_file.write("\n\n---\n\n")

        # 5. Process each file
        for file_path in files:
            doc_file.write(f"# File: `{file_path}`\n\n")
            print(f"Processing: {file_path}")

            content = read_file_contents(file_path)
            if not content:
                doc_file.write("> *Error reading file or file empty.*\n\n")
                continue

            # 6. Chunk the file's content
            chunks = chunk_code_by_function(content, file_path.suffix)
            print(f"  Found {len(chunks)} chunks")

            for chunk in chunks:
                # 7. Generate docs for each chunk
                documentation = doc_agent.generate_documentation(chunk['code'])
                doc_file.write(documentation)
                doc_file.write("\n\n")  # Add space between chunks

            doc_file.write("\n\n---\n\n")  # Separator between files

    print(f"Documentation complete! Saved to {output_file}")

if __name__ == "__main__":
    import sys
    target_dir = sys.argv[1] if len(sys.argv) > 1 else "."
    main(target_dir)