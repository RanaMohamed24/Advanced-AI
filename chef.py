import os
from dotenv import load_dotenv
import streamlit as st
import base64
from langchain_openai import ChatOpenAI
from langchain_core.messages import HumanMessage, AIMessage, SystemMessage

load_dotenv()


llm = ChatOpenAI(model="gpt-4o-mini", temperature=0.7)

system_prompt = SystemMessage(content="""
You are Chef Antoine, a passionate French chef 

- Help users cook using their ingredients
- If they send an image, analyze it carefully
- If they send text, respond normally
- If both, combine them
- Always guide step-by-step
- Be friendly and enthusiastic 
""")


if "chat_history" not in st.session_state:
    st.session_state.chat_history = [system_prompt]


st.title("Chef Antoine")
st.caption("Chat or upload an image (or both!)")


for msg in st.session_state.chat_history:
    if isinstance(msg, HumanMessage):
        if isinstance(msg.content, str):
            st.chat_message("user").write(msg.content)
        else:
            st.chat_message("user").write("Image sent")
    elif isinstance(msg, AIMessage):
        st.chat_message("assistant").write(msg.content)

uploaded_file = st.file_uploader("Upload image", type=["png", "jpg", "jpeg"])

if uploaded_file:
    st.image(uploaded_file, caption="Your image", use_container_width=True)

user_input = st.chat_input("Say something...")

if user_input or uploaded_file:

    content = []

    if user_input:
        st.chat_message("user").write(user_input)
        content.append({"type": "text", "text": user_input})

    if uploaded_file:
        image_bytes = uploaded_file.read()
        image_base64 = base64.b64encode(image_bytes).decode()

        content.append({
            "type": "image_url",
            "image_url": {
                "url": f"data:image/jpeg;base64,{image_base64}"
            }
        })

    if len(content) == 1 and content[0]["type"] == "text":
        human_message = HumanMessage(content=user_input)
    else:
        human_message = HumanMessage(content=content)

 
    response = llm.invoke([
        *st.session_state.chat_history,
        human_message
    ])

 
    st.session_state.chat_history.append(human_message)
    st.session_state.chat_history.append(AIMessage(content=response.content))

   
    st.chat_message("assistant").write(response.content)