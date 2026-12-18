from langchain_ollama import ChatOllama

llm = ChatOllama(
    model="qwen3:4b",
    base_url="http://127.0.0.1:11434",
    temperature=0,
    num_ctx=8192,
    reasoning=False,
    num_predict=512
)