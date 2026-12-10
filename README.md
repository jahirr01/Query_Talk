# QueryTalk – Natural Language to SQL Generator

QueryTalk is an AI-powered **Natural Language to SQL (Text-to-SQL) application** that allows users to interact with databases using simple English questions instead of writing SQL queries manually.

The project uses a hybrid approach combining **Google Gemini AI and a deterministic rule-based SQL generation engine**. Gemini handles flexible natural-language questions, while the offline rule-based engine acts as a fallback when the AI API is unavailable or there is no internet connection.

QueryTalk supports SQLite, MySQL, and PostgreSQL databases and provides an interactive Streamlit interface for generating queries, executing them, and viewing results.

---

## 🚀 Key Features

- **Natural Language to SQL:** Convert English questions into SQL queries without manually writing SQL.
- **AI-Powered SQL Generation:** Uses Google Gemini API to generate schema-aware SQL queries.
- **Offline SQL Generation:** Includes a deterministic rule-based fallback engine that works without an internet connection.
- **Hybrid Architecture:** Automatically provides an alternative query-generation mechanism when the Gemini API is unavailable.
- **Multiple Database Support:** Supports SQLite, MySQL, and PostgreSQL.
- **SQL Query Execution:** Execute generated SQL queries directly against the connected database.
- **Interactive Dashboard:** Provides a user-friendly interface using Streamlit.
- **Query History:** Maintains a history of previously generated queries.
- **SQL Validation:** Includes SQL validation and input sanitization steps.
- **Result Visualization:** Uses Pandas to organize and display database query results.
- **Error Handling:** Handles query-generation and database-execution errors.

---

## 🛠️ Technology Stack

| Technology | Purpose |
|---|---|
| Python | Core application development |
| Streamlit | Interactive web application |
| Google Gemini API | AI-based natural-language-to-SQL generation |
| SQLite | Database support |
| MySQL | Database support |
| PostgreSQL | Database support |
| Pandas | Data processing and result formatting |
| Regex | Pattern matching and query cleaning |
| SQLAlchemy (optional) | Database abstraction |
| LangChain utilities (optional) | Additional LLM-related functionality |

---

## 🏗️ System Architecture

QueryTalk follows a hybrid architecture consisting of an application layer and a database layer.

### High-Level Workflow

```text
                 USER
                   |
                   v
       Natural Language Question
                   |
                   v
          Streamlit Interface
                   |
                   v
          NLP Processing Layer
                   |
                   v
        SQL Generation Controller
                   |
          +--------+--------+
          |                 |
          v                 v
     GEMINI AI          OFFLINE MODE
          |                 |
          v                 v
   AI-Based SQL       Rule-Based SQL
    Generation         Generation
          |                 |
          +--------+--------+
                   |
                   v
           SQL Validation
                   |
                   v
           SQL Execution
                   |
          +--------+--------+
          |        |        |
          v        v        v
        SQLite   MySQL  PostgreSQL
          |        |        |
          +--------+--------+
                   |
                   v
           Query Results
                   |
                   v
          Pandas DataFrame
                   |
                   v
           Streamlit UI
```

---

## ⚙️ How QueryTalk Works

The application follows these major steps:

### 1. User Input

The user enters a question in natural language through the Streamlit interface.

Example:

```text
Show all employees whose salary is greater than 50000.
```

### 2. NLP Processing

The application processes the natural-language question to identify important information.

The processing pipeline includes:

- Text preprocessing
- Entity extraction
- Intent detection
- Column mapping
- Table inference
- SQL generation

### 3. AI-Based SQL Generation

In AI mode, QueryTalk uses the Google Gemini API to understand the user's question and generate an appropriate SQL query based on the database schema.

For example:

**Input:**

```text
Show all employees whose salary is greater than 50000.
```

**Generated SQL:**

```sql
SELECT *
FROM employees
WHERE salary > 50000;
```

### 4. Offline Rule-Based SQL Generation

QueryTalk also provides an offline SQL generation module.

This module is activated when an internet connection is unavailable or the Gemini API/server fails.

It uses three main techniques:

- **Rule-Based Templates:** Predefined SQL templates for common database operations.
- **Keyword Mapping:** Maps natural-language keywords to SQL operations.
- **Conditional Parsing:** Identifies conditions, operators, and query requirements using predefined rules.

#### Example of Keyword Mapping

| Natural Language | SQL Operation |
|---|---|
| Show / Display / List | SELECT |
| Count / Number of | COUNT() |
| Average | AVG() |
| Total / Sum | SUM() |
| Greater than / Above | > |
| Less than / Below | < |
| Sort by | ORDER BY |
| Group by | GROUP BY |

#### Example of Offline SQL Generation

**User Question:**

```text
Show employees with salary above 50000.
```

**Rule-Based Processing:**

1. Identifies the table as `employees`.
2. Recognizes the SELECT operation from the word "show".
3. Identifies `salary` as the column.
4. Detects "above" as the greater-than operator.
5. Extracts `50000` as the comparison value.
6. Generates the SQL query using predefined rules.

**Generated SQL:**

```sql
SELECT *
FROM employees
WHERE salary > 50000;
```

This approach provides basic SQL generation functionality without depending on an external AI service.

### 5. SQL Validation and Execution

After SQL generation, the query passes through the validation and sanitization stage.

The validated query is then executed against the selected database.

Supported databases:

- SQLite
- MySQL
- PostgreSQL

### 6. Displaying Results

The query results are processed using Pandas and displayed in the Streamlit interface in a structured tabular format.

### 7. Query History

The application also provides query history functionality, allowing users to refer to previously generated queries.

---

## 🤖 AI Mode vs Offline Mode

QueryTalk provides two approaches to SQL generation.

| Feature | Gemini AI Mode | Offline Rule-Based Mode |
|---|---|---|
| Technology | Google Gemini API | Predefined rules and templates |
| Internet | Required | Not required |
| Query flexibility | Handles more flexible natural language | Handles predefined patterns |
| Complex queries | More suitable | Limited |
| API dependency | Yes | No |
| Response mechanism | AI-based generation | Deterministic generation |
| Main purpose | Flexible SQL generation | Reliable fallback functionality |

The hybrid approach improves application reliability by providing an alternative when the external AI service cannot be accessed.

---

## 📊 Performance

The project reports the following query-generation performance:

| Component | Reported Performance |
|---|---|
| Gemini-based SQL generation | 94% accuracy |
| Offline rule-based SQL generation | 82% accuracy |
| Offline SQL generation latency | Approximately 10 ms |

**Note:** These are the reported project metrics. Accuracy depends on the evaluation dataset and testing conditions. The approximately 10 ms figure refers to reported query-generation latency, not necessarily database execution time.

---

## 🗄️ Database Support

QueryTalk supports multiple relational database systems.

| Database | Support |
|---|---|
| SQLite | Yes |
| MySQL | Yes |
| PostgreSQL | Yes |

Users can work with different database systems through the application's database connectivity functionality.

---

## 🔐 Error Handling and Reliability

QueryTalk is designed to provide a reliable query-generation experience.

Important mechanisms include:

- Fallback to offline SQL generation when the Gemini API is unavailable.
- SQL validation before execution.
- Input sanitization.
- Database error handling.
- Support for multiple database systems.
- Query history functionality.

**Security consideration:** Production deployments should additionally use parameterized queries, appropriate SQL parsing or allowlisting, restricted database permissions, and secure API-key management.

---

## 📁 Project Modules

The application is organized around the following logical modules:

| Module | Responsibility |
|---|---|
| Application Layer | Coordinates the application's main functionality |
| NLP Module | Processes natural-language questions |
| SQL Generator | Generates SQL using the AI model |
| Offline SQL Compiler | Generates SQL using predefined rules |
| Database Connectivity | Connects to supported databases |
| SQL Execution Engine | Validates and executes SQL queries |
| Query History Handler | Manages query history |
| Streamlit Interface | Provides user interaction and result display |

---

## 💡 Example Use Cases

Users can ask database-related questions in simple English.

**Example 1: Retrieve records**

```text
Show all employees.
```

**Example 2: Filter records**

```text
Find employees whose salary is above 50000.
```

**Example 3: Count records**

```text
Count the total number of employees.
```

**Example 4: Calculate average**

```text
Find the average salary of employees.
```

**Example 5: Sort records**

```text
Show employees sorted by salary.
```

The generated SQL depends on the connected database schema and the capabilities of the selected generation mode.

---

## 🎯 Project Objectives

- Simplify database interaction for users who do not have strong SQL knowledge.
- Convert natural-language questions into executable SQL queries.
- Integrate Large Language Models into practical database applications.
- Provide an offline alternative for SQL generation.
- Support multiple relational database systems.
- Improve reliability through hybrid AI and rule-based processing.
- Make database querying more accessible through an interactive interface.

---

## 🔮 Future Improvements

Possible future enhancements include:

- Support for more database systems.
- Improved understanding of complex natural-language questions.
- Advanced JOIN, subquery, and nested-query generation.
- Better schema understanding and automatic relationship detection.
- More advanced SQL validation and security controls.
- Query optimization and execution-time analysis.
- Additional data visualization options.
- Improved handling of ambiguous user questions.
- Expanded offline rule coverage.

---

## 🧠 Key Learnings

Working on QueryTalk provided practical experience in:

- Integrating Google Gemini API into Python applications.
- Building Natural Language Processing workflows.
- Understanding Text-to-SQL architecture.
- Implementing rule-based systems using predefined templates and conditional logic.
- Working with relational databases.
- Connecting Python applications to SQLite, MySQL, and PostgreSQL.
- Processing database results using Pandas.
- Building interactive applications using Streamlit.
- Implementing fallback mechanisms for external API failures.
- Understanding SQL validation and database error handling.

---

## 👨‍💻 Project Summary

QueryTalk is a hybrid AI-powered Natural Language to SQL application that bridges the gap between human language and relational databases. By combining Google Gemini-based SQL generation with a deterministic offline rule-based engine, it allows users to generate and execute SQL queries using simple English questions.

With support for SQLite, MySQL, and PostgreSQL, an interactive Streamlit interface, query history, and offline fallback functionality, QueryTalk demonstrates how Generative AI and traditional rule-based techniques can work together to build practical and reliable software applications.

**Core Technologies:** Python | Streamlit | Google Gemini API | NLP | SQL | SQLite | MySQL | PostgreSQL | Pandas | Regex

---

**Developed as an AI/ML and Generative AI project.**
