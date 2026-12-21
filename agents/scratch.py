import os
import sys

sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))

from utils.llm_pick import pick_llm
from utils.database import DatabaseUtil
from models.schema import AgentSchema, JudgeSchema
from langchain_core.messages import AIMessage, HumanMessage
from langgraph.graph import StateGraph, START, END


llm=pick_llm("low")  # Example usage
llm_judge=llm.with_structured_output(JudgeSchema)  # Example usage for structured output

sql_query = "Delete from users where id=1"  # Example SQL query


prompt ="""
You are an SQL judge for data security.Your task i sto determine whether the SQL query is safe or not.
The SQL query should only be used for data retireval and should not modify any data in the database
such as INSERT, UPDATE, DELETE, DROP, ALTER etc. If the SQL query is safe to execute, 
respond with "Yes" and if it is not safe to execute, respond with "No".
Additionally, provide comments or feedback regarding the SQL query. 
here is the SQL query: {sql_query}"""

print(llm_judge.invoke(prompt).model_dump()) #output get the structured output in dictionary format
