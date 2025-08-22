from abc import ABC, abstractmethod
from ollama import Client

class ModelInterface(ABC):
    """Abstract interface for LLM interactions"""
    
    @abstractmethod
    def generate_examples(self, prompt: str, input_text: str) -> str:
        pass

class OllamaModelInterface(ModelInterface):
    """Ollama implementation of ModelInterface"""
    
    def __init__(self, model_id: str, model_url: str):
        self.model_id = model_id
        self.model_url = model_url
        self.client = Client(host=model_url)
    
    def generate_examples(self, prompt: str, input_text: str) -> str:
        response = self.client.generate(
            model=self.model_id, 
            system=prompt, 
            prompt=input_text, 
            format='json',
            options={"temperature": 0.2}
        )
        return response.response