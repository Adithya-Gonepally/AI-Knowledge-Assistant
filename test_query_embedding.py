from app.services.embedding_service import embed_query

query = "What skills are required for a software developer?"

embedding = embed_query(query)

print("Embedding generated successfully!")
print("Dimensions:", len(embedding))
print("First 5 values:", embedding[:5])