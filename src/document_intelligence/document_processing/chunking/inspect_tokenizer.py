from transformers import AutoTokenizer

model_name='sentence-transformers/all-MiniLM-L6-v2'

tokenizer=AutoTokenizer.from_pretrained(model_name)

text="Policy number: 001-728194-A"

tokens=tokenizer.tokenize(text)


token_ids=tokenizer.encode(text,add_special_tokens=False)


print("Original text:", text)
print("Tokens:", tokens)
print("Token IDs:", token_ids)
print("Token count:", len(tokens))