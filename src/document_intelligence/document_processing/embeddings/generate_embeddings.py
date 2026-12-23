from sentence_transformers import SentenceTransformer


model_name = "sentence-transformers/all-MiniLM-L6-v2"
model=SentenceTransformer(model_name)

text = "The outstanding premium is USD 245.50."

token_ids=model.tokenizer.encode(
    text,
    add_special_tokens=True
)

tokens = model.tokenizer.convert_ids_to_tokens(token_ids)

print("Tokens:", tokens)
print("Token IDs:", token_ids)
print("Token count:", len(token_ids))