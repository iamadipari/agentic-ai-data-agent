
from agents.dataagent import data_agent
from langchain_core.messages import HumanMessage

if __name__ == "__main__":

    response = data_agent.invoke(
        {
            "messages": [
                HumanMessage(
                    content="""
                    Extract data from the API endpoint
                    https://pokeapi.co/api/v2/pokemon
                    and save it to data/extract in CSV format.

                    Then read data/extract/extracted_data.csv,
                    filter only the records where name is 'bulbasaur',
                    and save the transformed data to data/transform
                    in CSV format.
                    """
                )
            ],
            "route_response": ""
        }
    )

    print(response)
