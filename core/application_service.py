from typing import Optional, Tuple, List
import os
import json
from datetime import datetime
from langextract.data import Document, AnnotatedDocument
from .document_processor import DocumentProcessor
from .extraction_engine import ExtractionEngine
from .model_interface import OllamaModelInterface

class LangExtractService:
    """Main application service that orchestrates all operations"""
    
    def __init__(self, model_id: str = "gemma3:4b", model_url: str = "http://localhost:11434"):
        self.model_interface = OllamaModelInterface(model_id, model_url)
        self.extraction_engine = ExtractionEngine(self.model_interface)
        self.current_document: Optional[Document] = None
        self.current_file_path: Optional[str] = None
        self.current_jsonl_path: Optional[str] = None

    def load_file(self, file_path: str) -> Tuple[str, str]:
        """Load a file and return preview and full text"""
        preview_text, full_text = DocumentProcessor.load_file(file_path)
        full_text = self.sanitize_json_content(full_text)
        self.current_document = Document(text=full_text)
        self.current_file_path = file_path
        return preview_text, full_text

    def sanitize_json_content(self, full_text: str) -> str:
        """Replace curly quotes with standard double quotes in JSON content."""
        full_text = full_text.replace("“", ' ').replace("”", ' ')
        return full_text

    def load_jsonl_file(self, file_path: str):
        """Load a JSONL file and return preview and full text"""
        if file_path and file_path.endswith('.jsonl'):
            self.current_jsonl_path = file_path
        else:
            raise ValueError("Invalid JSONL file path")
    
    def generate_examples(self, prompt: str, input_text: str) -> str:
        """Generate examples for the given prompt and input"""
        return self.extraction_engine.generate_examples(prompt, input_text)
    
    def run_extraction(self, prompt: str, examples_json: str):
        """Run extraction on the currently loaded document"""
        if not self.current_document:
            raise ValueError("No document loaded")
        
        return self.extraction_engine.run_extraction(
            self.current_document, prompt, examples_json
        )
    def save_results(self, result_list, output_path: Optional[str] = None):
        """
        Save extraction results.
        Saves to results jsonl filename.jsonl.
        Creates folders if they do not exist.
        """
        if output_path is None:
            if self.current_file_path:
                base = os.path.splitext(os.path.basename(self.current_file_path))[0]
                timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
                output_path = f"results/jsonl/{base}_extraction_results_{timestamp}.jsonl"
            else:
                output_path = "results/jsonl/extraction_results.jsonl"

        # Ensure the directory exists
        os.makedirs(os.path.dirname(output_path), exist_ok=True)

        # Save the results
        self.extraction_engine.save_results(result_list, output_path)

    def visualize_results(self):
        """Visualize the extraction results"""
        jsonl_path = self.current_jsonl_path
        if jsonl_path:
            # remove extension and "_extraction_results_timestamp" inherited from jsonl_path
            base = os.path.splitext(os.path.basename(jsonl_path))[0]
            base = base.rsplit('_extraction_results', 1)[0]
            timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
            output_path = f"results/visualization/{base}_visualization_{timestamp}.html"
            os.makedirs(os.path.dirname(output_path), exist_ok=True)
            self.extraction_engine.visualize_results(jsonl_path, output_path)
            return output_path
        else:
            raise ValueError("No JSONL file loaded for visualization")

    def update_model_config(self, model_id: str, model_url: str):
        """Update model configuration"""
        self.model_interface = OllamaModelInterface(model_id, model_url)
        self.extraction_engine = ExtractionEngine(self.model_interface)