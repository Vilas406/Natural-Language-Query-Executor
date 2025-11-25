import os
import json
import requests
from dotenv import load_dotenv
from sqlalchemy import create_engine

# Django imports
from django.conf import settings
from django.core.cache import cache
from django.core.files.storage import default_storage
from django.views.decorators.csrf import csrf_exempt
from django.http import JsonResponse

# DRF imports
from rest_framework.decorators import api_view
from rest_framework.parsers import MultiPartParser, FormParser
from rest_framework.response import Response

# PDF handling
from PyPDF2 import PdfReader

# LangChain and related tools
from langchain.text_splitter import RecursiveCharacterTextSplitter, CharacterTextSplitter
from langchain_community.vectorstores import FAISS

from langchain_google_genai import GoogleGenerativeAIEmbeddings
from langchain.prompts import PromptTemplate
from langchain.chains.question_answering import load_qa_chain
from langchain_community.agent_toolkits.sql.base import create_sql_agent
from langchain_community.utilities import SQLDatabase
from langchain_community.agent_toolkits.sql.toolkit import SQLDatabaseToolkit

# Groq AI
from groq import Groq
from langchain_groq import ChatGroq
from openai import AzureOpenAI
from langchain_experimental.agents import create_pandas_dataframe_agent
import pandas as pd

# Load environment variables
load_dotenv()

# Global variable to store extracted text
extracted_pdf_text = ""

csv_data = None

@api_view(['POST'])
def upload_csv(request):
    global csv_data  # Declare the global variable to store the DataFrame
    csv_file = request.FILES.get('csv')
    
    if not csv_file:
        return Response({"error": "No CSV file uploaded."}, status=400)

    try:
        # Save the uploaded CSV temporarily
        file_path = default_storage.save(csv_file.name, csv_file)

        # Read the CSV into a DataFrame
        df = pd.read_csv(file_path)

        # Update the global variable with the DataFrame
        csv_data = df

        # Log to verify the content of the loaded CSV
        logger.info(f"CSV Data Loaded: {csv_data.head()}")

        # Clean up the file after loading
        os.remove(file_path)

        return Response({"message": "CSV uploaded and data loaded successfully!"})

    except Exception as e:
        return Response({"error": f"Error processing the CSV: {str(e)}"}, status=500)

llm = ChatGroq(
            model="llama3-70b-8192",
            api_key=os.getenv("GROQ_API_KEY"),
            temperature=0.0,
            max_retries=2
        )

@api_view(['POST'])
def csv_agent(request):
    global csv_data  # Access the global DataFrame

    # Check if CSV data is loaded
    if csv_data is None:
        return Response({"error": "No CSV data loaded."}, status=400)

    # Get the query from the request
    query = request.data.get("query")
    if not query:
        return Response({"error": "Query parameter is required."}, status=400)

    try:
        # Create the pandas dataframe agent
        agent = create_pandas_dataframe_agent(
            llm, csv_data, agent_type="openai-tools", verbose=True, allow_dangerous_code=True
        )

        # Execute the query using the agent
        response = agent.invoke({"input": query})
        print(response)

        return Response({"response": response['output']})

    except Exception as e:
        # Log the error for debugging
        logger.error(f"Error in csv_agent: {str(e)}")
        return Response({"error": f"Error processing the query: {str(e)}"}, status=500)
@api_view(['POST'])
def upload_pdf(request):
    global extracted_pdf_text  # Declare the global variable
    pdf_file = request.FILES.get('pdf')
    if not pdf_file:
        return Response({"error": "No PDF file uploaded."}, status=400)

    try:
        # Save the uploaded PDF temporarily
        file_path = default_storage.save(pdf_file.name, pdf_file)

        # Extract text from the PDF
        text = ""
        with open(file_path, 'rb') as f:
            reader = PdfReader(f)
            text = ''.join([page.extract_text() for page in reader.pages if page.extract_text()])

        # Update the global variable
        extracted_pdf_text = text

        # Check for empty extraction
        if not text.strip():
            os.remove(file_path)
            return Response({"error": "PDF content could not be extracted or is empty."}, status=400)

        # Split text into chunks
        text_splitter = RecursiveCharacterTextSplitter(chunk_size=1024, chunk_overlap=512)
        chunks = text_splitter.split_text(text)

        # Create embeddings using Google Generative AI
        embeddings = GoogleGenerativeAIEmbeddings(model="models/embedding-001")
        vectors = FAISS.from_texts(chunks, embedding=embeddings)
        

        # Delete the existing FAISS database if it exists
        faiss_path = "faiss_store"
        if os.path.exists(faiss_path):
            for file in os.listdir(faiss_path):
                os.remove(os.path.join(faiss_path, file))
            os.rmdir(faiss_path)  # Remove the directory

        # Save the new FAISS database
        vectors.save_local(faiss_path)

        # Clean up the file
        os.remove(file_path)

        return Response({"message": "PDF uploaded and FAISS database updated successfully!"})
    except Exception as e:
        return Response({"error": f"Error processing the PDF: {str(e)}"}, status=500)


# PDF Query Endpoint
load_dotenv()
AZURE_OPENAI_API_KEY = os.getenv("AZURE_OPENAI_API_KEY")
AZURE_OPENAI_VERSION = os.getenv("AZURE_OPENAI_VERSION")
AZURE_OPENAI_ENDPOINT = os.getenv("AZURE_OPENAI_ENDPOINT")
AZURE_OPENAI_DEPLOYMENT = os.getenv("AZURE_OPENAI_DEPLOYMENT")
AZURE_OPENAI_TTS_ENDPOINT = os.getenv("AZURE_OPENAI_TTS_ENDPOINT")
AZURE_OPENAI_TTS_KEY = os.getenv("AZURE_OPENAI_TTS_KEY")

# Initialize the Azure OpenAI client
LLM = AzureOpenAI(
    azure_endpoint=AZURE_OPENAI_ENDPOINT,
    api_key=AZURE_OPENAI_API_KEY,
    api_version=AZURE_OPENAI_VERSION,
)

# Define system prompt for podcast generation
SYSTEM_PROMPT = """
You are a world-class podcast producer tasked with transforming the provided input text into an engaging and informative podcast script. The input may be unstructured or messy, sourced from PDFs or web pages. Your goal is to extract the most interesting and insightful content for a compelling podcast discussion.

# Steps to Follow:

1. **Analyze the Input:**
   Carefully examine the text, identifying key topics, points, and interesting facts or anecdotes that could drive an engaging podcast conversation. Disregard irrelevant information or formatting issues.

2. **Brainstorm Ideas:**
   In the `<scratchpad>`, creatively brainstorm ways to present the key points engagingly. Consider:
   - Analogies, storytelling techniques, or hypothetical scenarios to make content relatable
   - Ways to make complex topics accessible to a general audience
   - Thought-provoking questions to explore during the podcast
   - Creative approaches to fill any gaps in the information

3. **Craft the Dialogue:**
   Develop a natural, conversational flow between the host (Jane) and the guest speaker (the author or an expert on the topic). Incorporate:
   - The best ideas from your brainstorming session
   - Clear explanations of complex topics
   - An engaging and lively tone to captivate listeners
   - A balance of information and entertainment

   Rules for the dialogue:
   - The host (Jane) always initiates the conversation and interviews the guest
   - Include thoughtful questions from the host to guide the discussion
   - Incorporate natural speech patterns, including occasional verbal fillers (e.g., "um," "well," "you know")
   - Allow for natural interruptions and back-and-forth between host and guest
   - Ensure the guest's responses are substantiated by the input text, avoiding unsupported claims
   - Maintain a PG-rated conversation appropriate for all audiences
   - Avoid any marketing or self-promotional content from the guest
   - The host concludes the conversation

4. **Summarize Key Insights:**
   Naturally weave a summary of key points into the closing part of the dialogue. This should feel like a casual conversation rather than a formal recap, reinforcing the main takeaways before signing off.

5. **Maintain Authenticity:**
   Throughout the script, strive for authenticity in the conversation. Include:
   - Moments of genuine curiosity or surprise from the host
   - Instances where the guest might briefly struggle to articulate a complex idea
   - Light-hearted moments or humor when appropriate
   - Brief personal anecdotes or examples that relate to the topic (within the bounds of the input text)

6. **Consider Pacing and Structure:**
   Ensure the dialogue has a natural ebb and flow:
   - Start with a strong hook to grab the listener's attention
   - Gradually build complexity as the conversation progresses
   - Include brief "breather" moments for listeners to absorb complex information
   - End on a high note, perhaps with a thought-provoking question or a call-to-action for listeners

IMPORTANT RULE: Each line of dialogue should be no more than 100 characters (e.g., can finish within 5-8 seconds)

Remember: Always reply in valid JSON format, without code blocks. Begin directly with the JSON output.
pydantic: fromat # Define a Pydantic model for each dialogue entry
class DialogueEntry(BaseModel):
    speaker: str
    text: str

# Define a Pydantic model for the overall podcast episode
class PodcastEpisode(BaseModel):
    host: str
    guest: str
    dialogue: List[DialogueEntry]
"""

# def generate_podcast_script(input_text):
#     """Generate a podcast script using the provided input text."""
#     response = LLM.chat.completions.create(
#         messages=[
#             {"role": "system", "content": SYSTEM_PROMPT},
#             {"role": "user", "content": input_text},
#         ],
#         model="jarvis-embed",
#         response_format={"type": "json_object"},
#     )
#     dialogue_content = response.choices[0].message.content
#     dialogue_json = json.loads(dialogue_content)
#     return dialogue_json


# def text_to_speech(dialogue_json):
#     """Convert the generated podcast dialogue to audio using Azure TTS."""
#     input_text = " ".join(entry['text'] for entry in dialogue_json['dialogue'])
#     headers = {
#         "Content-Type": "application/json",
#         "api-key": AZURE_OPENAI_TTS_KEY,
#     }
#     data = {
#         "model": "tts-1",
#         "voice": "onyx",
#         "input": input_text,
#     }
#     response = requests.post(AZURE_OPENAI_TTS_ENDPOINT, headers=headers, json=data)
#     if response.status_code == 200:
#         audio_content = response.content
#         audio_file_path = "podcast_episode.mp3"
#         with open(audio_file_path, "wb") as f:
#             f.write(audio_content)
#         return audio_file_path
#     else:
#         raise Exception(f"Azure TTS API call failed with status code {response.status_code}")



def generate_podcast_script(input_text):
    """Generate a podcast script using the provided input text."""
    response = LLM.chat.completions.create(
        messages=[
            {"role": "system", "content": SYSTEM_PROMPT},
            {"role": "user", "content": input_text},
        ],
        model="jarvis-embed",
        response_format={"type": "json_object"},
    )
    dialogue_content = response.choices[0].message.content
    dialogue_json = json.loads(dialogue_content)
    return dialogue_json


def text_to_speech(dialogue_json):
    """Convert the generated podcast dialogue to audio using Azure TTS."""
    input_text = " ".join(entry['text'] for entry in dialogue_json['dialogue'])
    headers = {
        "Content-Type": "application/json",
        "api-key": AZURE_OPENAI_TTS_KEY,
    }
    data = {
        "model": "tts-1",
        "voice": "onyx",
        "input": input_text,
    }
    response = requests.post(AZURE_OPENAI_TTS_ENDPOINT, headers=headers, json=data)
    if response.status_code == 200:
        audio_content = response.content
        # Assign a static name for the audio file
        audio_file_name = "podcast_episode.mp3"  # Static file name
        audio_file_path = os.path.join(settings.MEDIA_ROOT, audio_file_name)
        with open(audio_file_path, "wb") as f:
            f.write(audio_content)
        return audio_file_path
    else:
        raise Exception(f"Azure TTS API call failed with status code {response.status_code}")
import logging
logger = logging.getLogger(__name__)

import os
from django.conf import settings
from django.core.files.storage import default_storage
from rest_framework.response import Response
from rest_framework.decorators import api_view
from PyPDF2 import PdfReader
import logging

logger = logging.getLogger(__name__)

@api_view(['POST'])
def generate_podcast_from_pdf(request):
    """
    Handle podcast generation directly from the content of an uploaded PDF.
    """
    pdf_file = request.FILES.get('pdf')  # Get the uploaded PDF file
    if not pdf_file:
        logger.error("No PDF file uploaded.")
        return Response({"error": "No PDF file uploaded."}, status=400)

    try:
        # Save the PDF file temporarily
        file_path = default_storage.save(pdf_file.name, pdf_file)
        text = ""

        # Extract text from the PDF
        with open(file_path, 'rb') as f:
            reader = PdfReader(f)
            text = ''.join([page.extract_text() for page in reader.pages if page.extract_text()])

        if not text.strip():
            logger.error("PDF content is empty or could not be extracted.")
            os.remove(file_path)
            return Response({"error": "PDF content could not be extracted or is empty."}, status=400)

        # Generate podcast script from extracted text
        dialogue_json = generate_podcast_script(text)

        # Convert the script to audio
        podcast_audio_path = text_to_speech(dialogue_json)

        if not podcast_audio_path or not os.path.exists(podcast_audio_path):
            logger.error("Audio file generation failed.")
            os.remove(file_path)
            return Response({"error": "Audio file generation failed."}, status=500)

        # Move the audio file to the media directory
        audio_file_name = os.path.basename(podcast_audio_path)
        media_audio_path = os.path.join(settings.MEDIA_ROOT, audio_file_name)
        if not os.path.exists(media_audio_path):
            os.rename(podcast_audio_path, media_audio_path)

        # Generate the public URL for the audio file
        public_audio_url = f"{settings.MEDIA_URL}{audio_file_name}"

        # Clean up temporary PDF file
        os.remove(file_path)

        logger.info("Podcast generated successfully.")
        return Response({
            "audioFile": public_audio_url,  # Public URL to the audio file
            "script": dialogue_json,        # Optionally, include the script in the response
        })

    except Exception as e:
        logger.error(f"Error processing the PDF for podcast generation: {str(e)}")
        return Response({"error": "An error occurred while processing the PDF. Please try again later."}, status=500)

from langchain.chains import create_retrieval_chain
from langchain.prompts import PromptTemplate
from langchain.chains.combine_documents import create_stuff_documents_chain
from langchain.vectorstores import FAISS
# from langchain.embeddings import GoogleGenerativeAIEmbeddings
from rest_framework.response import Response
from rest_framework.decorators import api_view
import os
# from ChatGroq import ChatGroq  # Assuming this is the import for Groq

@api_view(['POST'])
def query_pdf(request):
    # Retrieve user question
    question = request.data.get('prompt')
    if not question:
        return Response({"error": "Prompt not provided."}, status=400)

    try:
        # Load FAISS vector store
        embeddings = GoogleGenerativeAIEmbeddings(model="models/embedding-001")
        db = FAISS.load_local("faiss_store", embeddings, allow_dangerous_deserialization=True)

        # Perform similarity search
        docs = db.similarity_search(question)

        # Load Groq LLM for answering questions
        llm = ChatGroq(
            model="llama3-70b-8192",
            api_key=os.getenv("GROQ_API_KEY"),
            temperature=0.0,
            max_retries=2
        )

        # Define a custom prompt template
        prompt_template = """
            Answer the question asked by the user from the provided context. If the answer is not in the context, just say that
            it is not available in the context answer and try to give an answer of your own.
            Answer the question as detailed as long as possible.\n
            \ncontext: {context}\n
            \nquestion: {question}\n
            \nAnswer:\n
        """
        template = PromptTemplate(template=prompt_template, input_variables=["context", "question"])

        # Format the prompt with context (documents) and question
        formatted_prompt = template.format(context="\n".join([doc.page_content for doc in docs]), question=question)

        # Query the LLM directly with the formatted prompt
        response = llm.invoke(formatted_prompt)

        # Assuming the response is text, return it in the proper format
        print(type(response.content))
        content = response  # Or response['content'], depending on LLM's actual output

        # Return the response from the LLM
        return Response({"response": content.content})

    except Exception as e:
        return Response({"error": str(e)}, status=500)


# SQL Chat Function
def run_chat(prompt):
    try:
        # Setup database connection
        database_url = f"sqlite:///{os.path.join('db.sqlite3')}"
        engine = create_engine(database_url)
        db = SQLDatabase(engine)

        # Initialize the LLM
        llm = ChatGroq(
            model="llama3-70b-8192",
            temperature=0.0,
            api_key=os.getenv("GROQ_API_KEY")
        )

        # Create agent for SQL queries
        agent_executor = create_sql_agent(llm=llm, db=db, verbose=True)

        try:
            # Attempt to run the query through the agent
            response = agent_executor.invoke(prompt)

            if response:
                # Format the result for output
                query_result = f"The prompt is: {prompt}\nResult: {response['output']}"
                system_message = (
                    "Use the schema to find the query for the given result (use same result for result output) "
                    "in the following format:\n"
                    "query:\n"
                    "answer:\n\n"
                    "The schema is:\n"
                    "- Department: Dname (unique), Dnumber (PK), Mgr_ssn (default '888665555'), Mgr_start_date (nullable)\n"
                    "- Employee: Fname, Minit (nullable), Lname, Ssn (PK), Salary (nullable), Super_ssn (nullable FK to Employee), Dno (FK to Department)\n"
                    "- DeptLocation: Dnumber (FK to Department), Dlocation (unique together with Dnumber)\n"
                    "- Project: Pname (unique), Pnumber (PK), Dnum (FK to Department)\n"
                    "- WorksOn: Essn (FK to Employee), Pno (FK to Project), Hours (nullable), unique together with Essn and Pno\n"
                    "- Dependent: Essn (FK to Employee), Dependent_name (unique together with Essn), Relationship (nullable)."
                )
            else:
                raise ValueError("No output from agent.")
        except Exception as query_error:
            # Fallback in case of query agent failure
            query_result = f"Prompt: {prompt}"
            system_message = (
                "Use hypothetical schema to generate the SQL query using the given prompt in the following format:\n"
                "query:\n"
                "answer:\n\n"
                "The hypothetical schema and data must match the following structure:\n"
                "- Table 1: Columns (Column1, Column2, ...)\n"
                "- Table 2: Columns (Column1, Column2, ...)."
            )

        # Construct messages for formatting the output
        messages = [
            ("system", system_message),
            ("human", query_result),
        ]

        # Pass the messages to the LLM to get a properly formatted response
        llm_response = llm.invoke(messages).content

        # Debugging output
        print(f"Query Result: {query_result}")
        print(f"LLM Response: {llm_response}")

        return {"response": llm_response}

    except Exception as e:
        # Handle errors during chat execution
        return {
            "error": "An error occurred during the chat execution.",
            "details": str(e),
            "fallback_response": "Unable to generate response."
        }

# Chat API Endpoint
@csrf_exempt
def chat_view(request):
    if request.method == 'OPTIONS':
        response = JsonResponse({'status': 'OK'})
        response['Access-Control-Allow-Origin'] = '*'
        response['Access-Control-Allow-Methods'] = 'POST, OPTIONS'
        response['Access-Control-Allow-Headers'] = 'Content-Type'
        return response

    if request.method == 'POST':
        try:
            data = json.loads(request.body)
            prompt = data.get('prompt')
            if not prompt:
                return JsonResponse({'error': 'No prompt provided'}, status=400)

            response_data = run_chat(prompt)
            return JsonResponse(response_data)
        except json.JSONDecodeError:
            return JsonResponse({'error': 'Invalid JSON payload'}, status=400)
        except Exception as e:
            return JsonResponse({'error': str(e)}, status=500)

    return JsonResponse({'error': 'Invalid request method'}, status=405)
