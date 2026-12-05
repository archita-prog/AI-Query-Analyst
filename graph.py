
from typing import TypedDict, Any

import pandas as pd
from langgraph.graph import StateGraph, START, END

from sql_executor import execute_query
from llm_generator import generate_sql
from schema_inspector import get_schema
from sql_validator import validate_sql
from visualizer import create_visualization
from insight_generator import generate_insight

from csv_sql_generator import generate_csv_sql
from csv_query_engine import execute_csv_query, validate_read_only_sql


class AnalystState(TypedDict, total=False):
    question: str
    source: str
    dataframe: Any
    schema: Any
    sql: str
    is_valid: bool
    validation_message: str
    result: Any
    retry_count: int
    execution_error: str
    execution_success: bool
    feedback: str
    insight: str


MAX_RETRIES = 3


def generate_sql_node(state: AnalystState):
    source = state.get("source", "postgresql")
    question = state["question"]

    print("\nGenerating SQL...")

    # Preserve the previous failure as feedback for the LLM.
    feedback = (
        state.get("feedback", "")
        or state.get("execution_error", "")
        or (
            state.get("validation_message", "")
            if not state.get("is_valid", False)
            else ""
        )
    )

    if source == "csv":
        df = state["dataframe"]

        schema = {
            column: str(dtype)
            for column, dtype in df.dtypes.items()
        }

        sql = generate_csv_sql(
            question,
            df,
            validation_error=feedback or None,
        )

    else:
        schema = state.get("schema") or get_schema()

        sql = generate_sql(
            question,
            schema,
            feedback or None,
        )

    # Clear consumed feedback. A new error will populate it again.
    return {
        "schema": schema,
        "sql": sql,
        "result": None,
        "is_valid": False,
        "execution_success": False,
        "execution_error": "",
        "validation_message": "",
        "feedback": "",
    }


def validate_sql_node(state: AnalystState):
    source = state.get("source", "postgresql")

    if source == "csv":
        is_valid, message = validate_read_only_sql(state["sql"])
    else:
        is_valid, message = validate_sql(state["sql"])

    print("\nValidation:", message)

    return {
        "is_valid": is_valid,
        "validation_message": message,
        "feedback": "" if is_valid else message,
    }


def route_after_validation(state: AnalystState):
    if state.get("is_valid", False):
        return "execute"

    if state.get("retry_count", 0) >= MAX_RETRIES:
        return "stop"

    return "retry"


def prepare_retry_node(state: AnalystState):
    retry_count = state.get("retry_count", 0) + 1

    print(f"\nRetry attempt: {retry_count}/{MAX_RETRIES}")

    return {"retry_count": retry_count}


def execute_sql_node(state: AnalystState):
    print("\nExecuting SQL...")

    source = state.get("source", "postgresql")

    if source == "csv":
        output = execute_csv_query(
            state["dataframe"],
            state["sql"],
        )
    else:
        output = execute_query(state["sql"])

    if output["success"]:
        print("SQL execution successful.")

        return {
            "result": output["data"],
            "execution_success": True,
            "execution_error": "",
            "feedback": "",
        }

    error = output["error"]

    print("\nSQL execution failed:")
    print(error)

    return {
        "result": None,
        "execution_success": False,
        "execution_error": error,
        "feedback": error,
    }


def route_after_execution(state: AnalystState):
    if state.get("execution_success", False):
        return "visualize"

    if state.get("retry_count", 0) >= MAX_RETRIES:
        return "stop"

    return "retry"


def visualization_node(state: AnalystState):
    result = state.get("result")

    if result is not None and not result.empty:
        create_visualization(
            result,
            f"Results: {state['question']}",
        )
    else:
        print("\nNo data available to visualize.")

    return {}


def insight_node(state: AnalystState):
    result = state.get("result")

    if result is None or result.empty:
        return {"insight": "No results were returned."}

    insight = generate_insight(state["question"], result)

    print("\nBusiness Insight:")
    print(insight)

    return {"insight": insight}


# Build the LangGraph workflow.
graph_builder = StateGraph(AnalystState)

graph_builder.add_node("generate_sql", generate_sql_node)
graph_builder.add_node("validate_sql", validate_sql_node)
graph_builder.add_node("execute", execute_sql_node)
graph_builder.add_node("prepare_retry", prepare_retry_node)
graph_builder.add_node("visualize", visualization_node)
graph_builder.add_node("insight", insight_node)

graph_builder.add_edge(START, "generate_sql")
graph_builder.add_edge("generate_sql", "validate_sql")

graph_builder.add_conditional_edges(
    "validate_sql",
    route_after_validation,
    {
        "execute": "execute",
        "retry": "prepare_retry",
        "stop": END,
    },
)

graph_builder.add_edge("prepare_retry", "generate_sql")

graph_builder.add_conditional_edges(
    "execute",
    route_after_execution,
    {
        "visualize": "visualize",
        "retry": "prepare_retry",
        "stop": END,
    },
)

graph_builder.add_edge("visualize", "insight")
graph_builder.add_edge("insight", END)

graph = graph_builder.compile()


if __name__ == "__main__":
    # Test 1: PostgreSQL
    result = graph.invoke({
        "question": "Which product generated the highest revenue?",
        "source": "postgresql",
        "retry_count": 0,
        "execution_success": False,
        "execution_error": "",
        "validation_message": "",
        "feedback": "",
    })

    print("\n--- PostgreSQL Results ---")
    print("Final SQL:")
    print(result.get("sql"))

    print("\nFinal Validation:")
    print(result.get("validation_message"))

    print("\nQuery Result:")
    print(result.get("result"))

    if not result.get("execution_success", False):
        print("\nPostgreSQL workflow did not complete successfully.")
        print(
            result.get("execution_error")
            or result.get("validation_message")
            or "Maximum retries reached."
        )
    else:
        print("\nFinal Business Insight:")
        print(result.get("insight", ""))

    # Test 2: CSV / SQLite
    test_df = pd.DataFrame({
        "Product": ["Laptop", "Headphones", "Shoes"],
        "Category": ["Electronics", "Electronics", "Fashion"],
        "Price": [65000, 3000, 4500],
    })

    csv_result = graph.invoke({
        "question": "Which product has the highest price?",
        "source": "csv",
        "dataframe": test_df,
        "retry_count": 0,
        "execution_success": False,
        "execution_error": "",
        "validation_message": "",
        "feedback": "",
    })

    print("\n--- CSV Results ---")
    print("Final SQL:")
    print(csv_result.get("sql"))

    print("\nQuery Result:")
    print(csv_result.get("result"))

    if not csv_result.get("execution_success", False):
        print("\nCSV workflow did not complete successfully.")
        print(
            csv_result.get("execution_error")
            or csv_result.get("validation_message")
            or "Maximum retries reached."
        )
    else:
        print("\nFinal Business Insight:")
        print(csv_result.get("insight", ""))
