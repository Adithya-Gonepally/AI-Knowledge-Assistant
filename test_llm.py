from app.services.llm_service import llm

response = llm.invoke(
    "Explain what Retrieval-Augmented Generation (RAG) is in three sentences."
)

print("Gemini response:")
print(response.text)