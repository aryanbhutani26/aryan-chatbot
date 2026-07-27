from dotenv import load_dotenv

load_dotenv()


from langchain_huggingface import ChatHuggingFace, HuggingFaceEndpoint
from langchain_core.messages import HumanMessage, AIMessage, SystemMessage
llm = HuggingFaceEndpoint(
    repo_id="tencent/Hy3",
    temperature=0.7,
   
)
model = ChatHuggingFace(llm=llm)
messages=[
    SystemMessage(content="")
]
print("Ask me anything! (Press Ctrl+C to exit)")
while True:
    prompt= input("You :")
    messages.append(HumanMessage(content=prompt))
    response = model.invoke(messages)
    messages.append(AIMessage(content=response.text))
    print("Bot: ",response.text)