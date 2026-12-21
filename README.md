# Agentic AI Data Agent

An LLM-powered, multi-agent Data Engineering Assistant built using **Python, LangGraph, LangChain, Google Gemini, and Pandas**.

The project allows users to perform data engineering tasks using natural-language instructions. An intelligent router identifies the task and delegates it to the appropriate specialist agent.

## 🚀 Project Overview

The Data Agent automates data engineering workflows through AI-powered agents and Python tools.

Currently demonstrated ETL workflow:

- Extract data from REST APIs.
- Store extracted data in CSV format.
- Transform datasets using Pandas.
- Execute multi-step ETL workflows through natural-language instructions.

## 🏗️ Architecture

## 🏗️ Architecture

The project uses a multi-agent architecture powered by LangGraph.
The Data Agent routes user requests to specialist agents.

### Workflow

```mermaid
flowchart TD
    A["User Input"] --> B["main.py"]
    B --> C["Data Agent"]
    C --> D["LLM Router"]

    D --> E["ETL Agent"]
    D --> F["SQL Agent"]

    E --> G["ETL Graph"]
    G --> H["LLM Node"]
    H --> I{"Tool call?"}

    I -->|Yes| J["Tool Node"]
    I -->|No| K["Final Response"]

    J --> L["Extract Tool"]
    J --> M["Transform Tool"]

    L --> N["REST API"]
    N --> O["Extract CSV"]

    O --> M
    M --> P["Pandas"]
    P --> Q["Transformed CSV"]

    L --> R["Tool Result"]
    M --> R
    R --> H

    K --> S["User"]
```

## 🚀 Project Demo

### Example: Pokémon API Extraction and Transformation

**User Request:**
Extract Pokémon data from `https://pokeapi.co/api/v2/pokemon` and save it as CSV. Then filter the data to retain only Bulbasaur.

**Workflow:**
1. User submits a natural-language ETL request.
2. Data Agent analyzes the request and routes it to the ETL Analyst.
3. ETL Analyst invokes the extraction tool.
4. Data is extracted from the Pokémon REST API and saved as CSV.
5. Transformation tool uses Pandas to filter the dataset.
6. The transformed CSV is saved in `data/transform/`.

**Output:**

| name | url |
|---|---|
| bulbasaur | https://pokeapi.co/api/v2/pokemon/1/ |

**Key concepts demonstrated:** LangGraph orchestration, LLM-based routing, tool calling, REST API extraction, Pandas transformations, and CSV file handling.


## 📸 Project Screenshots

### 1. Successful Agent Execution
![Project Execution](screenshots/project_execution.png)

### 2. Project Structure
![Project Structure](screenshots/project_structure.png)

### 3. Transformed CSV Output
![Extracted Output](screenshots/extract_output.png)
![Transformed Output](screenshots/transformed_output.png)



## 🛠️ Technology Stack

| Technology | Purpose |
|---|---|
| Python | Core programming language |
| LangGraph | Agent orchestration and workflow management |
| LangChain | LLM integration and tool calling |
| Google Gemini | Natural-language understanding and code generation |
| Pandas | Data transformation |
| Requests | REST API extraction |
| Pydantic | Structured state and routing schemas |
| CSV | Data storage format |

## 📂 Project Structure

```text
data_agent/
│
├── agents/
│   ├── data_agent.py
│   ├── etl_analyst.py
│   └── sql_analyst.py
│
├── models/
│   └── schema.py
│
├── utils/
│   ├── llm_pick.py
│   └── etl_tools.py
│
├── data/
│   ├── extract/
│   └── transform/
│
├── main.py
├── requirements.txt
├── .env
└── .gitignore
```

## ⚙️ Installation and Setup

### 1. Clone the repository

```bash
git clone https://github.com/iamadipari/agentic-ai-data-agent.git

cd agentic-ai-data-agent
```

### 2. Create a virtual environment

```bash
python -m venv .venv
```

Activate it on Windows:

```powershell
.venv\Scripts\activate
```

### 3. Install dependencies

```bash
pip install -r requirements.txt
```

### 4. Configure environment variables

Create a `.env` file in the project root:

```env
GOOGLE_API_KEY=your_gemini_api_key
```

Use your own Gemini API key. Never commit the `.env` file.

### 5. Run the application

```bash
python main.py
```

## 🔄 Example ETL Workflow

### Step 1: Extract data

API endpoint:

```text
https://pokeapi.co/api/v2/pokemon
```

User instruction:

```text
Extract data from the Pokémon API
and save it in data/extract
in CSV format.
```

Output:

```text
data/extract/extracted_data.csv
```

Sample extracted data:

| name | url |
|---|---|
| bulbasaur | https://pokeapi.co/api/v2/pokemon/1/ |
| ivysaur | https://pokeapi.co/api/v2/pokemon/2/ |
| venusaur | https://pokeapi.co/api/v2/pokemon/3/ |

### Step 2: Transform data

User instruction:

```text
Read the extracted CSV file.
Filter only records where name is bulbasaur.
Save the transformed data in data/transform
in CSV format.
```

Output:

```text
data/transform/transformed_data.csv
```

Expected result:

| name | url |
|---|---|
| bulbasaur | https://pokeapi.co/api/v2/pokemon/1/ |

## 🧠 Key Concepts Implemented

- Multi-agent architecture
- LLM-based task routing
- LangGraph state management
- Conditional graph execution
- Tool calling using LangChain
- Dynamic Pandas transformations
- API data extraction
- Model selection through a centralized LLM utility

## 🔮 Future Enhancements

- Support multiple data sources such as PostgreSQL and cloud storage.
- Add SQL query generation and execution workflows.
- Support JSON and Parquet output formats.
- Implement data quality validation.
- Add logging, monitoring, and error handling.
- Introduce secure execution of AI-generated transformations.
- Build a user-friendly interface.

## 👨‍💻 Author

**Aditya Parida**

GitHub: [@iamadipari](https://github.com/iamadipari)

Project Repository: [Agentic AI Data Agent](https://github.com/iamadipari/agentic-ai-data-agent)
