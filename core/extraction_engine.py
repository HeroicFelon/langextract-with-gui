import json
from typing import Sequence, List
from langextract.data import ExampleData, Extraction, Document, AnnotatedDocument
from .model_interface import OllamaModelInterface
import langextract as lx

class ExtractionEngine:
    """Core extraction functionality"""
    
    def __init__(self, model_interface: OllamaModelInterface):
        self.model_interface = model_interface
    
    def generate_examples(self, prompt: str, input_text: str) -> str:
        """Generate examples using the model"""
        return self.model_interface.generate_examples(prompt, input_text)
    
    def parse_examples(self, examples_json: str) -> Sequence[ExampleData]:
        """Parse JSON examples into ExampleData objects"""
        examples_data = json.loads(examples_json)
        parsed_examples = []
        
        for extraction in examples_data["extractions"]:
            extraction_obj = Extraction(
                extraction_class=extraction["extraction_class"],
                extraction_text=extraction["extraction_text"],
                attributes=extraction.get("attributes", None),
                char_interval=None,
                alignment_status=None,
                extraction_index=None,
                group_index=None,
                description=None,
            )
            
            example_data = ExampleData(
                text=extraction["extraction_text"],
                extractions=[extraction_obj],
            )
            parsed_examples.append(example_data)
        
        return parsed_examples
    
    def run_extraction(self, document: Document, prompt: str, examples_json: str):
        """Run the full extraction process"""
        parsed_examples = self.parse_examples(examples_json)
        
        result = lx.extract(
            text_or_documents=[document],
            prompt_description=prompt,
            examples=parsed_examples,
            model_id=self.model_interface.model_id,
            model_url=self.model_interface.model_url,
            fence_output=False,
            use_schema_constraints=False,
            max_workers=20,
            extraction_passes=3,
            language_model_params={"timeout": 6000 * 24}

        )
        
        return result
    
    def save_results(self, result_list, output_path):
        """Save extraction results to file"""
        lx.io.save_annotated_documents(result_list, output_name=output_path, output_dir=".")

    def visualize_results(self, jsonl_path, output_path):
        """Visualize the extraction results"""
        html_content = lx.visualize(jsonl_path)
        with open(output_path, "w", encoding="utf-8") as f:
            if hasattr(html_content, 'data'):
                f.write(html_content.data)  # pyright: ignore[reportAttributeAccessIssue] # For Jupyter/Colab
            else:
                f.write(html_content)
