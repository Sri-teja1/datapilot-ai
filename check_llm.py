def main():
    
    from core.llm import get_llm
    
    # Initialize our local AI model
    llm = get_llm()
    
    # Define the instruction for the model
    prompt = """
    You are a data engineering assistant.
    
    Explain the following SQL query in simple terms.
    Identify the table, columns and filtering condition.
    
    SELECT customer_id, transaction_amount
    FROM transactions
    WHERE transaction_amount > 1000;
    """
    
    # Send the prompt to the model
    response = llm.invoke(prompt)
    
    # Display the AI-generated response
    print(response.content)


if __name__ == "__main__":
    main()
