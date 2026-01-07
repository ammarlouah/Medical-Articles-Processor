# Medical Orthopedic Article Processing System

## Overview
A Python tool for automatically processing and classifying orthopedic medical research articles from PDF files. Extracts key information including anatomical regions, fracture types, and article summaries.

## Features
- **PDF Processing**: Extracts text from medical research PDFs
- **Automatic Classification**: Identifies anatomical regions (tibial plateau, pelvis, radius)
- **Fracture Detection**: Classifies fracture types and localizations
- **Section Extraction**: Extracts abstracts and conclusions
- **Command-line Interface**: Easy to use with argparse options

## Project Structure
```
medical-articles-processor/
├── main.py              # Main orchestrator
├── pdf_processor.py     # PDF text extraction
├── classifier.py        # Medical article classification
├── summarizer.py        # Text summarization
├── inference.py         # Command-line interface
├── config.py            # Configuration
├── data                 # data folder
├── requirements.txt     # Dependencies
└── README.md            # Documentation
```

## Installation

### 1. Clone the repository
```bash
git clone https://github.com/ammarlouah/medical-articles-processor.git
cd medical-articles-processor
```

### 2. Create virtual environment
**Windows:**
```bash
python -m venv venv
venv\Scripts\activate
```

**macOS/Linux:**
```bash
python -m venv venv
source venv/bin/activate
```

### 3. Install dependencies
```bash
pip install -r requirements.txt
python -m spacy download en_core_web_sm
```

### 4. Verify installation
```bash
python inference.py --help
```

## Usage

### Basic Commands

**Process a single PDF:**
```bash
python inference.py --pdf "path/to/article.pdf"
```

**Process multiple PDFs in a folder:**
```bash
python inference.py --folder "path/to/pdf/folder/"
```

**Save results to JSON file:**
```bash
python inference.py --pdf "article.pdf" --output "results.json"
```

**Display results in terminal:**
```bash
python inference.py --pdf "article.pdf" --display
```

### Advanced Options

**Verbose mode (for debugging):**
```bash
python inference.py --pdf "article.pdf" --verbose
```

**Combine multiple options:**
```bash
python inference.py --folder "articles/" --output "all_results.json" --display
```

### Deactivate virtual environment
When you're done:
```bash
deactivate
```

## Output Format

The system generates structured output with:
- File name
- Anatomical region(s)
- Fracture type(s)
- Localization(s)
- Extracted abstract
- Extracted conclusion
- Generated summary

## Configuration

You can customize classification patterns in `config.py`:
- Add new anatomical regions
- Define new fracture types
- Adjust extraction patterns

## Contact

**Project Maintainer**: Ammar LOUAH \
**Email**: ammarlouah9@gmail.com
