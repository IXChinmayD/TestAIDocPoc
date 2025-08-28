# from langchain_openai import ChatOpenAI, OpenAIEmbeddings
# from langchain.vectorstores import FAISS
# from langchain.chains import RetrievalQA
# from langchain.text_splitter import CharacterTextSplitter
# from langchain.schema import Document  # <-- LangChain Document
# import requests
# from io import BytesIO
# from docx import Document as DocxDocument


# # 1. Load Word document from URL
# url = ""
# response = requests.get(url)
# response.raise_for_status()

# file_stream = BytesIO(response.content)
# docx = DocxDocument(file_stream)

# # Extract paragraphs into LangChain Documents
# docs = [Document(page_content=para.text) for para in docx.paragraphs if para.text.strip()]

# # 2. Split into chunks
# splitter = CharacterTextSplitter(chunk_size=500, chunk_overlap=50)
# documents = splitter.split_documents(docs)

# # 3. Create embeddings + store in FAISS
# embeddings = OpenAIEmbeddings()
# vectorstore = FAISS.from_documents(documents, embeddings)

# # 4. Setup retriever
# retriever = vectorstore.as_retriever()

# # 5. RAG chain (Retriever + Generator)
# llm = ChatOpenAI(model="gpt-4")
# qa_chain = RetrievalQA.from_chain_type(llm, retriever=retriever)

# # 6. Ask questions
# query = "What is the age restriction policy in our organization?"
# answer = qa_chain.run(query)
# print(answer)


from mcp.server import Request, Response
from langchain_openai import ChatOpenAI, OpenAIEmbeddings
import os
from langchain.vectorstores import FAISS
from langchain.chains import RetrievalQA
from langchain.text_splitter import CharacterTextSplitter
from langchain.schema import Document
import requests
from io import BytesIO
from docx import Document as DocxDocument


# Load and process document once at startup
url = "D:\sample-privacy-policy-template.docx"  # Set your document URL here
with open(url, "rb") as f:
    file_stream = BytesIO(f.read()) 
    docx = DocxDocument(file_stream)
    docs = [Document(page_content=para.text) for para in docx.paragraphs if para.text.strip()]
splitter = CharacterTextSplitter(chunk_size=500, chunk_overlap=50)
documents = splitter.split_documents(docs)
embeddings = OpenAIEmbeddings()
vectorstore = FAISS.from_documents(documents, embeddings)
retriever = vectorstore.as_retriever()
os.environ["OPENAI_API_KEY"] = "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"
llm = ChatOpenAI(model="gpt-4")
qa_chain = RetrievalQA.from_chain_type(llm, retriever=retriever)

# MCP endpoint for RAG QA
@endpoint(path="/ask", method="POST")
def ask(request: Request) -> Response:
    data = request.json()
    query = data.get("query", "")
    answer = qa_chain.run(query)
    return Response.json({"answer": answer})

if __name__ == "__main__":
    Server().run()
    