from PySide6.QtWidgets import (QApplication, QMainWindow, QWidget, QVBoxLayout, QHBoxLayout, 
                               QLabel, QPushButton, QTextEdit, QLineEdit, QFileDialog, QMessageBox)
from PySide6.QtCore import QThread, Signal, QUrl
from PySide6.QtWebEngineWidgets import QWebEngineView
import sys
import os
from core.application_service import LangExtractService

class LangExtractApp(QMainWindow):
    def __init__(self):
        super().__init__()
        self.setWindowTitle("LangExtract - Structured Data Extractor")
        self.setGeometry(100, 100, 800, 600)
        
        # Initialize the core service
        self.service = LangExtractService()
        
        self.setup_ui()
        self.connect_signals()

    def setup_ui(self):
        """Set up the user interface"""
        main_widget = QWidget()
        self.setCentralWidget(main_widget)
        split_layout = QHBoxLayout()
        main_widget.setLayout(split_layout)

        # Left Pane
        left_layout = QVBoxLayout()
        split_layout.addLayout(left_layout)

        # File browsing section
        left_layout.addLayout(self.create_file_section())
        
        # Input text area
        left_layout.addWidget(QLabel("Input Text Preview:"))
        self.input_text = QTextEdit()
        self.input_text.setReadOnly(True)
        left_layout.addWidget(self.input_text)

        # Prompt section
        left_layout.addLayout(self.create_prompt_section())

        # Examples section
        left_layout.addWidget(QLabel("Examples (JSON format):"))
        self.examples_text = QTextEdit()
        left_layout.addWidget(self.examples_text)

        self.generate_examples_button = QPushButton("Generate Examples")
        left_layout.addWidget(self.generate_examples_button)

        # Model configuration section
        left_layout.addLayout(self.create_model_section())

        # Run section
        left_layout.addLayout(self.create_run_section())

        # Output section
        left_layout.addWidget(QLabel("Extraction Results:"))
        self.output_text = QTextEdit()
        self.output_text.setReadOnly(True)
        left_layout.addWidget(self.output_text)

        # Right Pane
        right_layout = QVBoxLayout()
        split_layout.addLayout(right_layout)
        # JSONL file browsing section
        right_layout.addLayout(self.create_jsonl_file_section())
        self.visualize_results_button = QPushButton("Visualize Results")
        right_layout.addWidget(self.visualize_results_button)
        self.web_view = QWebEngineView()
        right_layout.addWidget(self.web_view)

    def create_file_section(self) -> QHBoxLayout:
        """Create file browsing section"""
        file_layout = QHBoxLayout()
        
        file_label = QLabel("Browse for File (.pdf, .md, .txt):")
        file_layout.addWidget(file_label)

        self.file_path_edit = QLineEdit()
        self.file_path_edit.setReadOnly(True)
        file_layout.addWidget(self.file_path_edit)

        self.browse_button = QPushButton("Browse")
        file_layout.addWidget(self.browse_button)

        return file_layout
    
    def create_jsonl_file_section(self) -> QHBoxLayout:
        """Create JSONL file browsing section"""
        file_layout = QHBoxLayout()

        file_label = QLabel("Browse for JSONL File (.jsonl):")
        file_layout.addWidget(file_label)

        self.jsonl_path_edit = QLineEdit()
        self.jsonl_path_edit.setReadOnly(True)
        file_layout.addWidget(self.jsonl_path_edit)

        self.jsonl_browse_button = QPushButton("Browse")
        file_layout.addWidget(self.jsonl_browse_button)

        return file_layout

    def create_prompt_section(self) -> QHBoxLayout:
        """Create prompt input section"""
        prompt_layout = QHBoxLayout()
        
        prompt_label = QLabel("Prompt:")
        prompt_layout.addWidget(prompt_label)

        self.prompt_edit = QLineEdit(self.get_default_prompt())
        prompt_layout.addWidget(self.prompt_edit)

        return prompt_layout

    def create_model_section(self) -> QHBoxLayout:
        """Create model configuration section"""
        model_layout = QHBoxLayout()
        
        model_id_label = QLabel("Model ID:")
        model_layout.addWidget(model_id_label)
        self.model_id_edit = QLineEdit("gemma3:4b")
        model_layout.addWidget(self.model_id_edit)

        model_url_label = QLabel("Model URL:")
        model_layout.addWidget(model_url_label)
        self.model_url_edit = QLineEdit("http://localhost:11434")
        model_layout.addWidget(self.model_url_edit)

        return model_layout

    def create_run_section(self) -> QHBoxLayout:
        """Create run and progress section"""
        run_layout = QHBoxLayout()
        
        self.run_button = QPushButton("Run Extraction")
        run_layout.addWidget(self.run_button)

        self.progress_label = QLabel("Ready")
        run_layout.addWidget(self.progress_label)

        return run_layout

    def connect_signals(self):
        """Connect button signals to methods"""
        self.browse_button.clicked.connect(self.upload_file)
        self.jsonl_browse_button.clicked.connect(self.upload_jsonl_file)
        self.generate_examples_button.clicked.connect(self.generate_examples)
        self.run_button.clicked.connect(self.run_extraction)
        self.model_id_edit.textChanged.connect(self.update_model_config)
        self.model_url_edit.textChanged.connect(self.update_model_config)
        self.visualize_results_button.clicked.connect(self.visualize_results)

    def upload_file(self):
        """Handle file upload"""
        file_path, _ = QFileDialog.getOpenFileName(
            self, "Select File", "", 
            "PDF files (*.pdf);;Markdown files (*.md);;Text files (*.txt);;JSONL files (*.jsonl);;All files (*)"
        )
        
        if not file_path:
            return
            
        try:
            self.progress_label.setText("Loading file...")
            preview_text, full_text = self.service.load_file(file_path) # pyright: ignore[reportGeneralTypeIssues]
            
            self.file_path_edit.setText(file_path)
            if self.input_text:
                self.input_text.setPlainText(preview_text)
            self.progress_label.setText(f"File loaded: {len(full_text)} characters")
            
        except Exception as e:
            QMessageBox.critical(self, "Error", f"Failed to load file: {e}")
            self.progress_label.setText("Error loading file")

    def upload_jsonl_file(self):
        """Handle JSONL file upload"""
        file_path, _ = QFileDialog.getOpenFileName(
            self, "Select JSONL File", "", 
            "JSONL files (*.jsonl);;All files (*)"
        )
        
        if not file_path:
            return
            
        try:
            self.progress_label.setText("Loading file...")
            self.service.load_jsonl_file(file_path)
            self.jsonl_path_edit.setText(file_path)
            #self.progress_label.setText(f"File loaded: {len(full_text)} characters")
            
        except Exception as e:
            QMessageBox.critical(self, "Error", f"Failed to load file: {e}")
            self.progress_label.setText("Error loading file")

    def generate_examples(self):
        """Handle example generation"""
        if not self.validate_inputs_for_examples():
            return
            
        try:
            self.progress_label.setText("Generating examples...")
            self.generate_examples_button.setEnabled(False)
            
            prompt = self.prompt_edit.text()
            input_text = self.input_text.toPlainText()
            
            examples = self.service.generate_examples(prompt, input_text)
            self.examples_text.setPlainText(examples)
            self.progress_label.setText("Examples generated successfully")
            
        except Exception as e:
            QMessageBox.critical(self, "Error", f"Failed to generate examples: {e}")
            self.progress_label.setText("Error generating examples")
        finally:
            self.generate_examples_button.setEnabled(True)

    def run_extraction(self):
        """Handle extraction execution"""
        if not self.validate_inputs_for_extraction():
            return
            
        try:
            self.progress_label.setText("Running extraction...")
            self.run_button.setEnabled(False)
            
            prompt = self.get_short_prompt()
            examples = self.examples_text.toPlainText()
            
            result = self.service.run_extraction(prompt, examples)
            
            # Debug: Check what we got back
            result_list = list(result) # type: ignore
            print(f"DEBUG: Got {len(result_list)} documents")
            if result_list:
                for i, doc in enumerate(result_list):
                    print(f"DEBUG: Document {i}: {len(doc.extractions)} extractions")
            
            # Display results summary
            result_summary = self.format_results_summary(result_list)
            self.output_text.setPlainText(result_summary)
            
            # Only save if we have results
            if result_list and any(doc.extractions for doc in result_list):
                self.service.save_results(result_list)
                self.progress_label.setText(f"Extraction complete - saved results")
                
            else:
                self.progress_label.setText("Extraction complete - no extractions found")

        except Exception as e:
            QMessageBox.critical(self, "Error", f"Failed to run extraction: {e}")
            self.progress_label.setText("Error running extraction")
        finally:
            self.run_button.setEnabled(True)

    def visualize_results(self):
        """Visualize the extraction results"""
        try:
            output_path = self.service.visualize_results()
            if output_path:
                self.web_view.setUrl(QUrl.fromLocalFile(os.path.abspath(output_path)))
            else:
                QMessageBox.warning(self, "Warning", "No JSONL file path available")

        except ValueError as ve:
            QMessageBox.warning(self, "Warning", str(ve))
        except Exception as e:
            QMessageBox.critical(self, "Error", f"Failed to visualize results: {e}")

    def update_model_config(self):
        """Update model configuration when fields change"""
        model_id = self.model_id_edit.text()
        model_url = self.model_url_edit.text()
        
        if model_id and model_url:
            try:
                self.service.update_model_config(model_id, model_url)
                self.progress_label.setText("Model configuration updated")
            except Exception as e:
                self.progress_label.setText(f"Error updating model config: {e}")

    def validate_inputs_for_examples(self) -> bool:
        """Validate inputs required for example generation"""
        if not self.prompt_edit.text().strip():
            QMessageBox.warning(self, "Warning", "Please enter a prompt")
            return False
        if not self.input_text.toPlainText().strip():
            QMessageBox.warning(self, "Warning", "Please load a file first")
            return False
        return True

    def validate_inputs_for_extraction(self) -> bool:
        """Validate inputs required for extraction"""
        if not self.service.current_document:
            QMessageBox.warning(self, "Warning", "Please load a file first")
            return False
        if not self.prompt_edit.text().strip():
            QMessageBox.warning(self, "Warning", "Please enter a prompt")
            return False
        if not self.examples_text.toPlainText().strip():
            QMessageBox.warning(self, "Warning", "Please generate or enter examples first")
            return False
        return True

    def format_results_summary(self, results) -> str:
        """Format extraction results for display"""
        if not results:
            return "No results found"
            
        summary = f"Extraction Results Summary:\n"
        summary += f"Documents processed.\n\n"
        
        for i, doc in enumerate(results):
            summary += f"Document {i + 1}:\n"
            summary += f"  Extractions found: {len(doc.extractions)}\n"
            
            for j, extraction in enumerate(doc.extractions[:5]):  # Show first 5
                summary += f"  {j + 1}. {extraction.extraction_class}: {extraction.extraction_text[:100]}...\n"
            
            if len(doc.extractions) > 5:
                summary += f"  ... and {len(doc.extractions) - 5} more\n"
            summary += "\n"
        
        summary += "Full results saved to 'extraction_results.jsonl'"
        return summary

    def get_short_prompt(self) -> str:
        """Get a short prompt text"""
        return """
        You are an information extraction assistant. Your task is to generate sample extraction 
        entries for a given topic or issue.
        """

    def get_default_prompt(self) -> str:
        """Get the default prompt text"""
        return """
        You are an information extraction assistant. Your task is to generate sample extraction 
        entries for a given topic or issue.

        Input:
        topic_or_issue: A short description of the domain, subject, or problem (for example, 
        “remote work challenges,” “climate change impacts,” or “hypertension treatment guidelines”).

        Instructions:
        1. Produce exactly five extraction entries formatted as a JSON array under the key "extractions".
        2. Each extraction entry must be a JSON object with three fields:
        - "extraction_class": A category label relevant to the topic (e.g., "challenge", "benefit", 
        "stakeholder", "recommendation", "symptom").
        - "extraction_text": A realistic snippet or phrase that exemplifies that class.
        - "attributes": A JSON object of contextual key-value pairs (for example, {"severity": "high"}, 
        {"stakeholder": "employees"}, {"time_frame": "long-term"}).

        3. Choose extraction_class values that cover a range of perspectives on the topic_or_issue.
        4. Ensure extraction_text uses exact wording and does not paraphrase.
        5. Make attributes domain-appropriate, supplying at least one attribute per entry.
        6. Return only valid JSON—no extra commentary.
        7. IMPORTANT!!! KEYS MUST BE IN ENGLISH: VALUES MUST BE IN LANGUAGE OF THE INPUT TEXT!!! 
        IF THE INPUT TEXT IS IN A NON-ENGLISH LANGUAGE, THE VALUES MUST BE IN THAT LANGUAGE. 
        ELSE, VALUES MUST BE IN ENGLISH.

        YOUR RESPONSE MUST FOLLOW THE FOLLOWING OUTPUT STRUCTURE:

        {
        "extractions": [
            {
            "extraction_class": "challenge",
            "extraction_text": "difficulty collaborating across time zones",
            "attributes": {
                "stakeholder": "managers",
                "severity": "medium"
            }
            },
            {
            "extraction_class": "benefit",
            "extraction_text": "improved work-life balance",
            "attributes": {
                "frequency": "daily",
                "stakeholder": "employees"
            }
            },
            … three more entries …
        ]
        }
        """


class LangExtractApplication:
    """Application entry point and coordinator"""
    
    def __init__(self):
        self.app = QApplication(sys.argv)
        self.window = LangExtractApp()
    
    def run(self):
        """Start the application"""
        self.window.show()
        return self.app.exec()


if __name__ == "__main__":
    app = LangExtractApplication()
    sys.exit(app.run())