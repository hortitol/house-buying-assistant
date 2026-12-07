# House Buying Assistant

A conversational real estate assistant implemented using two different approaches: a **rule-based dialogue system** and an **LLM-based chatbot**. Both systems help users find suitable properties based on their preferences, using exact matching and K-NN similarity ranking to recommend houses for sale or rent.

## Overview

This project was developed for the *Speech and Dialogue Processing* (*Tractament de la Veu i el Diàleg*) course at the Universitat Politècnica de Catalunya (UPC). Its main purpose is to develop and compare two conversational systems capable of helping users find houses that match their requirements, including price, location, number of bedrooms, surface area, and other property characteristics.

The project is divided into two main implementations:

- **Rule-Based System (`rule_based_chatbot.py`):** A deterministic conversational assistant that guides users through predefined questions. It includes input validation, approximate string matching, conversation navigation commands, and a K-NN-based similarity system to recommend suitable properties.
- **LLM-Based System (`llm_based_chatbot.ipynb`):** An assistant powered by the `Qwen2.5-Coder-3B-Instruct` language model. It uses function calling (tools) to interpret natural language requests and perform property searches, while keeping the search logic under the control of Python. It also incorporates input/output guardrails, parameter validation, and prompt injection protection mechanisms.

Both implementations share the same underlying search approach, distinguishing between exact matches and similar properties. They also apply a rental affordability constraint, ensuring that monthly rent does not exceed 35% of the user's stated household income.

> **Language Note:** Although this README and the repository structure are in English, the conversational interfaces of both systems are implemented in English. The source code contains comments and documentation primarily in Catalan and Spanish, while the original technical report (`report.pdf`) is written in Spanish. The Jupyter Notebook also includes explanatory sections in Catalan.

## Authors

- [**Uriel Gil Palma**](https://github.com/urielopp)
- **Hugo Ortí Toledo**

## Repository Structure

```text
house-buying-assistant/
├── code/
│   ├── rule_based_chatbot.py       # Rule-based real estate conversational assistant
│   └── llm_based_chatbot.ipynb     # LLM-based chatbot using Qwen and function calling
├── data/
│   ├── house_data.json             # Property database and dialogue configuration for the rule-based system
│   └── house_data_LLM.json         # Adapted property database and dialogue configuration for the LLM-based system
├── report.pdf                      # Full project report and implementation details (in Spanish)
└── README.md
```

## Requirements & Data

### Software & Libraries

- **Python 3.x**
- **PyTorch (`torch`)** (required to run the language model)
- [**Transformers**](https://huggingface.co/docs/transformers) (model and tokenizer loading)
- **IPython** (notebook display utilities; normally included in Jupyter environments)

The implementations also use the following Python standard libraries:

- `re` (regular expressions and input processing)
- `json` (database loading and processing)
- `sys` (program execution control)
- `difflib` (approximate string matching)

The LLM-based implementation additionally uses:

- `transformers` (loading and running the language model)
- `IPython.display` (notebook output formatting)

Install the main dependencies via `pip`:

```bash
pip install torch transformers ipython
```

The LLM-based implementation uses the following pretrained model from Hugging Face:

- [Qwen/Qwen2.5-Coder-3B-Instruct](https://huggingface.co/Qwen/Qwen2.5-Coder-3B-Instruct)

The model and tokenizer are downloaded automatically when the notebook loads them. Sufficient computational resources are required to run the model.

### Data

Both systems use JSON files containing the available properties and the information needed to guide the conversation. Both datasets are included in the repository under the `data/` directory.

- **`house_data.json`:** Database used by the rule-based system. Contains the available houses, predefined questions, associated messages, and weights.
- **`house_data_LLM.json`:** Adapted version of the database for the LLM-based system. Includes the property information, additional questions, and keywords required by the LLM implementation.

Both files contain property attributes such as transaction type (sale or rent), price, location, bedrooms, bathrooms, square meters, floor, elevator availability, terrace, and commercial use.

The LLM-specific database is a separate version adapted to the requirements of the language model.

> **Important:** Both implementations originally use environment-specific file paths to load their JSON databases. These paths must be updated to match the location of the repository on your machine before running the programs. The JSON files are assumed to have a valid structure and format.

## Usage

### Rule-Based System

The rule-based implementation uses `data/house_data.json`.

Before running the script, update the JSON file path in `rule_based_chatbot.py` to point to the location of `house_data.json`.

For example, if running the script from the repository root, the relative path would be:

```python
data_path = "data/house_data.json"
```

Once the path has been configured, run the assistant from the repository root:

```bash
python3 code/rule_based_chatbot.py
```

The assistant will start an interactive dialogue, asking predefined questions about the user's housing preferences.

Available commands include:

- `skip` / `any`: Skip the current question.
- `back` / `undo`: Return to the previous question.
- `restart` / `reset`: Restart the search.
- `quit` / `exit`: Exit the assistant.

### LLM-Based System

The LLM-based implementation is provided as a Jupyter Notebook and uses `data/house_data_LLM.json`.

1. Open `code/llm_based_chatbot.ipynb` in Google Colab or a compatible Jupyter environment.
2. Make sure the repository and its `data/` directory are accessible from the notebook environment.
3. Update the default `file_path` parameter in the `find_suitable_houses()` function to point to `house_data_LLM.json`. For example, when using the repository cloned in Google Colab, the path could be:

   ```python
   file_path = '/content/house-buying-assistant/data/house_data_LLM.json'
   ```

4. Ensure the required dependencies are installed and that sufficient computational resources are available.
5. Execute all notebook cells.

The notebook automatically loads the pretrained language model and tokenizer, defines the search tool, initializes the conversation, and starts the interactive assistant.

Users can express their housing preferences directly in natural language rather than answering a predefined sequence of questions.

The assistant also supports `help`, `quit`, and `exit` commands.

## Project Report

The complete technical report (`report.pdf`) provides further details about the system architecture, development methodology, implementation decisions, improvements, testing examples, and comparison between both approaches.
