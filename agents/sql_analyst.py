
import os
import sys

sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))

from dotenv import load_dotenv
load_dotenv()

from utils.llm_pick import pick_llm
from utils.database import DatabaseUtil
from models.schema import AgentSchema, JudgeSchema
from langchain_core.messages import AIMessage, HumanMessage
from langgraph.graph import StateGraph, START, END


# -------------------------------------- AI Agent Code--------------------------------------

def extract_text(content):
    if isinstance(content, str):
        return content

    if isinstance(content, list):
        return "\n".join(
            item["text"] for item in content
            if isinstance(item, dict) and item.get("type") == "text"
        )

    return str(content)



def curated_qs(state: AgentSchema) -> AgentSchema:

    user_question = state.user_questions

    llm = pick_llm("low")

    prompt = f"""
    Rewrite the user's question into one clear, concise question.

    Rules:
    - Return only one rewritten question.
    - Do not provide multiple options.
    - Do not explain your changes.
    - Do not use Markdown.

    User Question: {user_question}
    """

    response = llm.invoke(prompt).content
    response = extract_text(response).strip()

    state.curated_qs = response

    return state

def prompt_query_context(state: AgentSchema) -> AgentSchema:

    curated_question = state.curated_qs

    conn_details = {
        "host": os.environ['host'],
        "port": os.environ['port'],
        "user": os.environ['user'],
        "password": os.environ['password'],
        "dbname": os.environ['database']
    }

    obj = DatabaseUtil(conn_details)

    schema_info = obj.schema_details("public")

    prompt = f"""
    You are an SQL analyst agent. Your task is to convert the user's natural language
    query into Postgres SQL query that can be executed on the database. You are provided
    with the user's original query and the schema details of the database, including
    table names, column names, data types, and sample data for each table so that
    you can understand the structure of the database and generate an accurate SQL query.
    Unless user explicitly asks for specific number of rows, always limit the output to 10 rows.
    Note - Just generate the SQL query without any explanation or additional text because
    this query will be executed directly on the database. So, the output should be SQL
    ready to be executed without any modifications.

    User's Original Query: {curated_question}

    Database Schema Details:
    {schema_info}
    """

    state.prompt_query_context = prompt

    return state


# Generate SQL Query Node
def generate_sql(state: AgentSchema) -> AgentSchema:

    prompt = state.prompt_query_context

    llm = pick_llm("medium")

    generated_sql_query = llm.invoke(prompt).content

    generated_sql_query = extract_text(generated_sql_query)

   
    state.generated_sql_query = generated_sql_query.strip()

    return state



# Is safe Node

def is_safe_sql(state: AgentSchema) -> AgentSchema:

    sql_query = state.generated_sql_query.strip()

    # Remove SQL markdown fences if present
    sql_query = sql_query.replace("```sql", "").replace("```", "").strip()

    # Remove trailing semicolon(s)
    sql_query = sql_query.rstrip(";").strip()

    # Basic validation
    if not sql_query:
        state.is_safe = "No"
        state.comments = "SQL query is empty."
        return state

    import re

    # Allow only SELECT or WITH statements
    if not re.match(r"^\s*(SELECT|WITH)\b", sql_query, re.IGNORECASE):
        state.is_safe = "No"
        state.comments = "Only SELECT queries are allowed."
        return state

    # Reject multiple SQL statements
    if ";" in sql_query:
        state.is_safe = "No"
        state.comments = "Multiple SQL statements are not allowed."
        return state

    llm = pick_llm("medium")
    llm_judge = llm.with_structured_output(JudgeSchema)

    prompt = f"""
    You are an SQL Judge for data security.

    Determine whether the following SQL query is safe.

    The query must only retrieve data and must not modify
    the database.

    Reject INSERT, UPDATE, DELETE, DROP, ALTER, TRUNCATE,
    CREATE or other database-modifying commands.

    If safe, respond Yes. Otherwise respond No.
    Provide comments explaining your decision.

    SQL Query:
    {sql_query}
    """

    response = llm_judge.invoke(prompt)

    state.is_safe = response.answer
    state.comments = response.comments

    # Save cleaned SQL query
    state.generated_sql_query = sql_query

    return state


# Canceled SQL Query Node
def canceled_sql(state: AgentSchema) -> AgentSchema:

    comments = state.comments

    state.final_answer = (
        f"The generated SQL query was deemed unsafe to execute. "
        f"The reason provided by the judge is: {comments}. "
        "Therefore, the SQL query will not be executed."
    )

    state.messages = state.messages + [
        AIMessage(content=state.final_answer)
    ]

    return state


# Execute SQL Query Node
def execute_sql(state: AgentSchema) -> AgentSchema:

    sql_query = state.generated_sql_query

    conn_details = {
        "host": os.environ['host'],
        "port": os.environ['port'],
        "user": os.environ['user'],
        "password": os.environ['password'],
        "dbname": os.environ['database']
    }

    obj = DatabaseUtil(conn_details)

    execution_result = obj.execute_sql(sql_query)

    state.sql_query_execution_result = str(execution_result)

    return state


# Represent the final answer Node
def represent_final_answer(state: AgentSchema) -> AgentSchema:

    execution_result = state.sql_query_execution_result
    curated_question = state.curated_qs

    llm = pick_llm("low")

    prompt = f"""
    You are an SQL analyst agent. Your task is to provide a final answer to the user based on the
    execution result of the SQL query and the user's original question. The final answer should be
    concise, clear, and directly address the user's query. Avoid including any SQL code or technical
    details in the final answer. The final answer should be in a user-friendly format that is easy to
    understand. If the execution result is empty or does not provide a clear answer to the user's question, explain this in the final answer.

    Here is the execution result: {execution_result}

    Here is the user's original question: {curated_question}
    """

    llm_response = llm.invoke(prompt).content

    llm_response = extract_text(llm_response)

    state.final_answer = llm_response
    state.messages = state.messages + [
        AIMessage(content=llm_response)
    ]

    return state


# ------------------------------------------- Graph Building -------------------------------------------

sql_agent_graph = StateGraph(AgentSchema)

# Nodes
sql_agent_graph.add_node("curate_ques", curated_qs)
sql_agent_graph.add_node("prompt_query_context", prompt_query_context)
sql_agent_graph.add_node("generate_sql", generate_sql)
sql_agent_graph.add_node("is_safe_sql", is_safe_sql)
sql_agent_graph.add_node("canceled_sql", canceled_sql)
sql_agent_graph.add_node("execute_sql", execute_sql)
sql_agent_graph.add_node("represent_final_answer", represent_final_answer)

# Edges
sql_agent_graph.add_edge(START, "curate_ques")
sql_agent_graph.add_edge("curate_ques", "prompt_query_context")
sql_agent_graph.add_edge("prompt_query_context", "generate_sql")
sql_agent_graph.add_edge("generate_sql", "is_safe_sql")


def is_safe_sql_edge(state: AgentSchema):
    if state.is_safe == "Yes":
        return "execute_sql"
    return "canceled_sql"


sql_agent_graph.add_conditional_edges(
    "is_safe_sql",
    is_safe_sql_edge,
    {
        "execute_sql": "execute_sql",
        "canceled_sql": "canceled_sql"
    }
)

sql_agent_graph.add_edge("canceled_sql", END)
sql_agent_graph.add_edge("execute_sql", "represent_final_answer")
sql_agent_graph.add_edge("represent_final_answer", END)

# Compile the Graph
sql_analyst = sql_agent_graph.compile()


if __name__ == "__main__":

    # Optional
    from IPython.display import Image

    img = Image(sql_analyst.get_graph().draw_mermaid_png())

    with open("sql_analyst_graph.png", "wb") as f:
        f.write(img.data)

    input_schema = {
        "messages": [],
        "user_questions": "What are the different types of Payment Methods we have in our database?",
        "curated_qs": "",
        "prompt_query_context": "",
        "generated_sql_query": "",
        "is_safe": "No",
        "comments": "",
        "sql_query_execution_result": "",
        "final_answer": ""
    }

    # Execute the Graph
    sql_analyst_response = sql_analyst.invoke(input_schema)

    print(sql_analyst_response['messages'])
    print("********************************")

    print(sql_analyst_response['generated_sql_query'])
    print("********************************")

    print(sql_analyst_response['sql_query_execution_result'])
    print("********************************")

    print(sql_analyst_response['prompt_query_context'])
    print("********************************")

    print(sql_analyst_response['final_answer'])
