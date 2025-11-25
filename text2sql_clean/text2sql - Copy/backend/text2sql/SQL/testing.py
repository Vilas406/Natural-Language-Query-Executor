def query_pdf(prompt):
    """
    Endpoint to query the uploaded PDF using a user prompt.
    """
    # prompt = request.data.get('prompt', '')  # Get the prompt text
    # pdf_text = request.data.get('pdf_text', '')  # The text extracted from the uploaded PDF

    # if not prompt:
    #     return Response({"error": "Prompt not provided."}, status=400)
    # if not pdf_text:
    #     return Response({"error": "PDF text not provided."}, status=400)

    # Set up ChatGroq model instance
    llm = ChatGroq(
        model="llama3-groq-70b-8192-tool-use-preview",
        temperature=0.0,
        max_retries=2,
        api_key=os.getenv("GROQ_API_KEY")
    )

    # Define messages to send to ChatGroq
    messages = [
        (
            "system",
            f"You are a PDF querying assistant. The text to analyze is: '{pdf_text}'. Please respond to the following query based on this text.",
        ),
        (
            "human",
            prompt,
        ),
    ]

    try:
        # Query the LLM and retrieve response content
        ai_msg = llm.invoke(messages).content
        response_text = f"Query: {prompt}\n\nResult from PDF: {ai_msg}"  # Simplified response
        return Response({"response": response_text})

    except Exception as e:
        # Handle errors and return error response
        return Response({"error": str(e)}, status=500)


    except Exception as e:
        return Response({"error": f"Error querying the PDF: {str(e)}"}, status=500)

