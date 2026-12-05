import streamlit as st
import os
from openai import OpenAI
from dotenv import load_dotenv

# Load the secret key from the .env file
load_dotenv()
client = OpenAI(api_key=os.getenv("OPENAI_API_KEY"))

# --- The "R" (Retrieval) part ---
# Read the knowledge file
with open("knowledge.txt", "r", encoding="utf-8") as f:
    knowledge_text = f.read()

# Simple retrieval: we just give the whole text as context (not scalable, but fine for a demo)
# A real RAG would chunk this and use a vector database.
def get_context(query):
    # In a real app, you would search for the most relevant chunks here.
    # For this demo, we just return the whole document.
    return knowledge_text

# --- The "G" (Generation) part ---
def get_llm_response(user_query):
    context = get_context(user_query)
    
    # This is the prompt that instructs the LLM to use our context
    system_prompt = f"""You are a helpful assistant. Answer the user's question using ONLY the provided context. 
    If the answer is not in the context, say "I don't know based on the provided information."
    
    Context:
    {context}
    """
    
    response = client.chat.completions.create(
        model="gpt-3.5-turbo", # You can change this to a newer model if you prefer
        messages=[
            {"role": "system", "content": system_prompt},
            {"role": "user", "content": user_query}
        ]
    )
    return response.choices[0].message.content

# --- Streamlit UI ---
st.title("My Simple RAG Chatbot")
st.write("Ask me anything about the knowledge base!")

# Initialize chat history in session state
if "messages" not in st.session_state:
    st.session_state.messages = []

# Display previous chat messages
for message in st.session_state.messages:
    with st.chat_message(message["role"]):
        st.markdown(message["content"])

# React to user input
if prompt := st.chat_input("What is your question?"):
    # Display user message
    st.chat_message("user").markdown(prompt)
    # Add user message to chat history
    st.session_state.messages.append({"role": "user", "content": prompt})

    # Get and display assistant response
    with st.chat_message("assistant"):
        with st.spinner("Thinking..."):
            response = get_llm_response(prompt)
            st.markdown(response)
    # Add assistant response to chat history
    st.session_state.messages.append({"role": "assistant", "content": response})