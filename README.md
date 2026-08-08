# School AI Agent

A LangFlow-based AI agent for querying school data stored in PostgreSQL.

The project combines a general-purpose SQL tool with custom domain-specific tools for retrieving and filtering student classifications. Users can ask questions in natural language, and the agent decides which tool is the most appropriate for the task.

## Features

- Natural-language queries over school data
- Retrieval of student points and calculated marks for a selected activity
- Filtering of classifications by marks or points
- General ad-hoc SQL queries over the school database
- Custom LangFlow components implemented in Python
- Shared framework-independent application logic
- PostgreSQL database
- Docker Compose based local deployment
- Flow definition stored as JSON and loaded into LangFlow at startup

## Architecture

The flow contains a LangFlow Agent connected to three tools:

1. `run_sql_query`
2. `get_classification`
3. `get_filtered_classification`

The agent is instructed to prefer specialized application tools whenever they directly match the user's request. The general SQL tool is used for ad-hoc database questions that are not covered by the specialized tools.

## How the Flow Works

1. The user enters a question through `Chat Input`.
2. The message is passed to the LangFlow Agent.
3. The agent evaluates the request and selects an appropriate tool.
4. A specialized classification tool is preferred for classification-related queries.
5. The SQL Database tool is used for more general database queries.
6. The selected tool retrieves or processes the required data.
7. The tool result is returned to the LLM.
8. The agent formulates a final natural-language response.
9. The response is displayed through `Chat Output`.

## Tools

### Classification By Activity

The `get_classification` tool retrieves students' points and calculated marks for a selected activity.

Inputs:

- `activity_name` - name of the activity
- `subject_name` - name of the subject
- `school_year` - school year in `YYYY/YYYY` format
- `semester` - `1` or `2`

The LangFlow component delegates validation, database access, and classification calculation to shared application logic and returns the result as a Langflow table.

### Filtered Classification

The `get_filtered_classification` tool retrieves a classification and filters it according to a selected condition.

Inputs:

- `activity_name`
- `subject_name`
- `school_year`
- `semester`
- `column` - `marks` or `points`
- `operator` - one of:
  - `lt` - less than
  - `le` - less than or equal to
  - `eq` - equal to
  - `ge` - greater than or equal to
  - `gt` - greater than
- `bound` - numeric comparison value

Example condition:

```text
column = marks
operator = ge
bound = 3
```

This selects students whose mark is greater than or equal to 3.

### SQL Database

The `run_sql_query` tool executes SQL queries against the PostgreSQL database.

It is intended for general database questions that do not require specialized application logic.

Examples include:

- counting students enrolled in a subject
- listing activities for a subject realization
- finding students without recorded evaluations
- aggregating results across several activities

## Database Model

The application works with the following core tables.

### `student`

Stores students.

Important columns:

- `id_student` - primary key
- `username` - unique student username
- `email` - optional unique email address

### `realizace_predmet`

Represents a concrete realization of a subject in a particular school year and semester.

Important columns:

- `id_realizace_predmet` - primary key
- `nazev_predmet` - subject name
- `skolni_rok` - school year
- `pololeti` - semester

The combination of `nazev_predmet`, `skolni_rok`, and `pololeti` is unique.

### `student_realizace_predmet`

Associates students with subject realizations.

Important columns:

- `id_student`
- `id_realizace_predmet`

The pair forms the primary key.

This table should be used to determine which students are enrolled in a subject realization. Enrollment should not be inferred from evaluation records because a student can be enrolled without having an evaluation yet.

### `aktivita`

Stores activities belonging to a subject realization.

Important columns:

- `id_aktivita` - primary key
- `id_realizace_predmet` - foreign key
- `nazev_aktivita`
- `popis_aktivita`
- `datum_aktivita`
- `povinnost_aktivita`
- `poradi_aktivita`
- `minimum`
- `maximum`

### `hodnoceni`

Stores points awarded to students for activities.

Important columns:

- `id_student`
- `id_aktivita`
- `pocet_body`
- `datum_hodnoceni`

The pair `(id_aktivita, id_student)` forms the primary key, so a student can have at most one evaluation record for a given activity.

### Relationships

```text
student N:M realizace_predmet through student_realizace_predmet
realizace_predmet 1:N aktivita
student 1:N hodnoceni
aktivita 1:N hodnoceni
student N:M aktivita through hodnoceni
```

## Project Structure

A typical project layout is:

```text
.
├── docker-compose.yml
├── .env
├── .env.example
├── README.md
│
├── flows/
│   └── school_agent.json
│
├── custom_components/
│   └── school/
│       ├── __init__.py
│       ├── classification_by_activity_component.py
│       └── filtered_classification_by_activity_component.py
│
├── shared_logic/
│   ├── __init__.py
│   ├── get_classification.py
│   ├── filter_dataframe.py
│   └── ...
│
└── db/
    └── init/
        └── ...
```

### `custom_components`

Contains LangFlow-specific components.

These classes define:

- LangFlow inputs and outputs
- Tool Mode configuration
- tool descriptions
- conversion between LangFlow data types and application data

The components remain relatively thin and delegate application logic to `shared_logic`.

### `shared_logic`

Contains framework-independent Python logic.

Typical responsibilities include:

- validation
- database access
- classification calculation
- DataFrame filtering
- reusable domain logic

### `flows`

Contains exported LangFlow flow definitions.

The main flow is:

```text
flows/school_agent.json
```

It is loaded automatically by LangFlow when the container starts.

## Requirements

For the default Docker-based setup:

- Docker
- Docker Compose
- an OpenAI API key

## Configuration

Create a local `.env` file from the example file:

```bash
cp .env.example .env
```

Add the required environment variables.

Example:

```env
OPENAI_API_KEY=your_api_key_here
```

## LangFlow Configuration

The Docker Compose configuration exposes the custom components, shared application logic, and exported flows to the LangFlow container.

Typical configuration:

```yaml
volumes:
  - ./custom_components:/app/custom_components
  - ./shared_logic:/app/shared_logic
  - ./flows:/app/flows:ro

environment:
  LANGFLOW_COMPONENTS_PATH: /app/custom_components
  LANGFLOW_LOAD_FLOWS_PATH: /app/flows
  PYTHONPATH: /app
```

## Running the Project

### 1. Clone the repository

```bash
git clone <repository-url>
cd <repository-directory>
```

### 2. Create the environment file

```bash
cp .env.example .env
```

Fill in the required values in `.env`.

Configure the API key required by the selected LLM provider.

### 3. Start the containers

```bash
docker compose up -d
```

### 4. Check container status

```bash
docker compose ps
```

Both PostgreSQL and LangFlow should be running.

### 5. Open LangFlow

Open:

```text
http://localhost:8000
```

The `school_agent` flow should be available after startup if `LANGFLOW_LOAD_FLOWS_PATH` is configured correctly.

### 6. Open the Playground

Open the `school_agent` flow and start the Playground.

You can now query the school database in natural language.

## Example Queries

### Retrieve a classification

```text
Show the classification (marks) for activity P1 in MVZKL3P,
school year 2024/2025, semester 1.
```

The agent should prefer the specialized `get_classification` tool.

### Filter students by mark

```text
Show students with mark 3 or worse for activity P2
in MATKL12, school year 2024/2025, semester 1.
```

The agent can use the `get_filtered_classification` tool with:

### Filter students by points

```text
Show students who received fewer than 50 points for activity P1
in MATKL12, school year 2024/2025, semester 2.
```

### General database query

```text
How many students are enrolled in MATL3
in semester 1 of school year 2024/2025?
```

This type of question is suitable for the general SQL Database tool.

## Stopping the Project

Stop the containers:

```bash
docker compose down
```

To also remove project volumes:

```bash
docker compose down -v
```
