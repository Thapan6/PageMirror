import os
from langchain_core.prompts import PromptTemplate
from langchain_core.runnables import RunnablePassthrough
from langchain_core.output_parsers import StrOutputParser
from langchain_chroma import Chroma
from langchain_huggingface import HuggingFaceEmbeddings
from langchain_groq import ChatGroq
from dotenv import load_dotenv

load_dotenv()

def load_retriever(persist_directory="vectordb"):
    embeddings = HuggingFaceEmbeddings(model_name="all-MiniLM-L6-v2")
    vectorstore = Chroma(
        persist_directory=persist_directory,
        embedding_function=embeddings,
        collection_name="pagemirror_kb"
    )
    retriever = vectorstore.as_retriever(
        search_type="similarity",
        search_kwargs={"k": 5}
    )
    return retriever

def load_llm():
    return ChatGroq(
        model="llama-3.1-8b-instant",
        api_key=os.getenv("GROQ_API_KEY"),
        temperature=0.2
    )

def detect_intent(page_text: str, llm) -> str:
    """
    Detects the search intent type of the landing page.
    """
    prompt = f"""
Analyze the following landing page content and identify its primary search intent.
Choose exactly one from: informational, navigational, transactional, commercial.

Also identify the main target keyword of this page.

Respond in this exact format:
Intent: <intent_type>
Keyword: <main_keyword>

Landing page content:
{page_text[:1000]}
"""
    response = llm.invoke(prompt)
    return response.content

def generate_rag_queries(intent: str, page_text: str) -> list:
    """
    Generates specific queries for RAG retrieval
    based on detected intent.
    """
    base_queries = [
        "What are Google's E-E-A-T content quality requirements?",
        "What does Google say about helpful content guidelines?",
        "What are Core Web Vitals requirements for good page experience?",
        "What does Google recommend for meta tags and page structure?",
    ]

    intent_queries = {
        "transactional": [
            "What does Google say about transactional landing pages?",
            "Google requirements for product and service pages",
        ],
        "informational": [
            "What does Google say about informational content quality?",
            "Google guidelines for educational and informational pages",
        ],
        "commercial": [
            "What does Google say about commercial investigation pages?",
            "Google requirements for comparison and review pages",
        ],
        "navigational": [
            "What does Google say about brand and navigational pages?",
        ]
    }

    for key in intent_queries:
        if key in intent.lower():
            return base_queries + intent_queries[key]

    return base_queries

def analyze_with_rag(page_data: dict, retriever, llm) -> dict:
    page_text = page_data.get("page_text", "")

    # Step 1 — Detect intent
    intent_response = detect_intent(page_text, llm)
    print(f"Intent detected: {intent_response}")

    # Step 2 — Generate queries
    queries = generate_rag_queries(intent_response, page_text)

    # Step 3 — Retrieve relevant docs for each query
    all_context = []
    sources = []

    for query in queries:
        docs = retriever.invoke(query)
        for doc in docs:
            all_context.append(
                f"[{doc.metadata['category']}]\n{doc.page_content}"
            )
            source_url = doc.metadata.get('source', '')
            if source_url and source_url not in sources:
                sources.append(source_url)

    combined_context = "\n\n".join(all_context[:5])

    # Step 4 — Analyze content and intent match
    analysis_prompt = f"""
You are PageMirror — an SEO audit expert analyzing landing pages against Google's official documentation.

Google Documentation Context:
{combined_context}

Landing Page Details:
URL: {page_data.get('url')}
Detected Intent: {intent_response}
Page Content Preview: {page_text[:1500]}

Based on Google's official guidelines above, analyze this landing page and provide:

You MUST respond in EXACTLY this format. 
STRICT RULES:
- Maximum 3 items per field separated by |
- No newlines inside any field
- No bullet points or dashes
- No extra text before or after
- All 5 fields must be present

CONTENT_SCORE: 72
INTENT_SCORE: 65
CONTENT_ISSUES: first issue only | second issue only | third issue only
INTENT_ISSUES: first issue only | second issue only | third issue only
RECOMMENDATIONS: first fix only | second fix only | third fix only
"""

    response = llm.invoke(analysis_prompt)
    raw_output = response.content
    print("=== RAW LLM OUTPUT ===")
    print(repr(raw_output))
    print("=== END RAW OUTPUT ===")

    # Parse response
    lines = raw_output.strip().split("\n")
    parsed = {}
    for line in lines:
        if ":" in line:
            key, value = line.split(":", 1)
            parsed[key.strip()] = value.strip()

    try:
        content_score = int(parsed.get("CONTENT_SCORE", "60").strip().split()[0])
    except:
        content_score = 60

    try:
        intent_score = int(parsed.get("INTENT_SCORE", "60").strip().split()[0])
    except:
        intent_score = 60
    content_issues = parsed.get("CONTENT_ISSUES", "").split("|")
    intent_issues = parsed.get("INTENT_ISSUES", "").split("|")
    recommendations = parsed.get("RECOMMENDATIONS", "").split("|")

    return {
        "detected_intent": intent_response,
        "content_score": content_score,
        "intent_score": intent_score,
        "content_issues": [i.strip() for i in content_issues if i.strip()],
        "intent_issues": [i.strip() for i in intent_issues if i.strip()],
        "recommendations": [r.strip() for r in recommendations if r.strip()],
        "sources": sources
    }