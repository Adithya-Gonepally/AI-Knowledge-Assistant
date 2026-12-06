
import re
from sqlalchemy.orm import Session

from app.services.llm_service import llm
from app.services.search_service import search_similar_chunks


def is_greeting(query: str) -> bool:
    greetings = {
        "hi",
        "hello",
        "hey",
        "hello there",
        "hey there",
        "good morning",
        "good afternoon",
        "good evening",
        "how are you",
        "how are you doing",
        "thanks",
        "thank you",
        "goodbye",
        "bye"
    }

    normalized = re.sub(r"[^\w\s]", "", query.lower()).strip()

    return normalized in greetings



def is_document_question(query: str) -> bool:
    document_patterns = [
        r"\b(document|documents|pdf|file|files|upload|uploaded)\b",
        r"\b(resume|cv|college|university|cgpa|gpa)\b",
        r"\b(education|qualification|degree|percentage|marks)\b",
        r"\b(experience|skills|projects|certifications)\b",
        r"\b(my|this|the)\s+(report|notes|document|file)\b",
        r"\baccording to\b",
        r"\bbased on\b",
        r"\bfrom my\b",
        r"\bin my\b",
        r"\bin the document\b",
        r"\bmentioned in\b",
        r"\bwritten in\b",
        r"\bsummarize\b",
        r"\bextract\b",
        r"\bwhat does (my|the|this|uploaded)\b",
        r"\bwhat is mentioned\b"
    ]

    return any(
        re.search(pattern, query.lower())
        for pattern in document_patterns
    )



def retrieve_context(
    query: str,
    user_id: int,
    conversation_id: int,
    db: Session,
    limit: int = 5
):
    results = search_similar_chunks(
        query=query,
        user_id=user_id,
        conversation_id=conversation_id,
        db=db,
        limit=limit
    )

    context = "\n\n".join(
        [
            f"Source: {result['filename']}, "
            f"Page: {result['page_number']}\n"
            f"Content: {result['content']}"
            for result in results
        ]
    )

    return context, results


def generate_general_answer(
    query: str,
    chat_history: str = ""
):
    prompt = f"""
    You are a helpful AI assistant.

    Answer the user's question naturally and conversationally.
    You can answer greetings, general knowledge questions,
    and everyday questions using your general knowledge.

    Do not claim to have read or accessed any documents.
    If the user asks for information from a personal document,
    do not invent it.

    Conversation History:
    {chat_history}

    Current Question:
    {query}

    Answer:
    """

    response = llm.invoke(prompt)

    return response.text


def generate_answer(
    query: str,
    context: str,
    chat_history: str = ""
):
    prompt = f"""
    You are an AI Knowledge Assistant.

    Answer the user's question using the provided document context
    and conversation history.

    Use ONLY the document context for factual information.
    Use conversation history to understand references and follow-up questions.

    If the document context does not contain the answer, clearly say:
    "I couldn't find this information in your documents."

    Conversation History:
    {chat_history}

    Document Context:
    {context}

    Current Question:
    {query}

    Answer:
    """

    response = llm.invoke(prompt)

    return response.text


def answer_question(
    query: str,
    user_id: int,
    conversation_id: int,
    db: Session,
    chat_history: str = ""
):
    # 1. Handle greetings and casual conversation
    if is_greeting(query):
        answer = generate_general_answer(
            query=query,
            chat_history=chat_history
        )

        return {
            "answer": answer,
            "sources": []
        }

    # 2. Handle general knowledge questions
    if not is_document_question(query):
        answer = generate_general_answer(
            query=query,
            chat_history=chat_history
        )

        return {
            "answer": answer,
            "sources": []
        }

    # 3. Handle document-related questions through RAG
    context, sources = retrieve_context(
        query=query,
        user_id=user_id,
        conversation_id=conversation_id,
        db=db
    )

    if not context:
        return {
            "answer": "I couldn't find relevant information in this conversation's documents.",
            "sources": []
        }

    answer = generate_answer(
        query=query,
        context=context,
        chat_history=chat_history
    )

    return {
        "answer": answer,
        "sources": sources
    }
