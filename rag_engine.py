from transformers import AutoTokenizer, AutoModelForSeq2SeqLM

model_name = "google/flan-t5-base"

tokenizer = AutoTokenizer.from_pretrained(model_name)
model = AutoModelForSeq2SeqLM.from_pretrained(model_name)


def generate_answer(question, context):

    prompt = f"""
You are an academic research assistant.

Using the provided document context, give a clear and complete answer.

If the user asks for the abstract, provide a concise summary of the paper.

Context:
{context}

Question:
{question}

Answer in 3-5 complete sentences.
"""

    inputs = tokenizer(
        prompt,
        return_tensors="pt",
        truncation=True,
        max_length=1024
    )

    outputs = model.generate(
        inputs["input_ids"],
        max_length=200
    )

    answer = tokenizer.decode(outputs[0], skip_special_tokens=True)

    return answer