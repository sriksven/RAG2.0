import streamlit as st
import asyncio
import sys

from agent_orchestrator import agent

# Set page config for a stunning dark UI
st.set_page_config(
    page_title="The Local Sentinel",
    page_icon="🛡️",
    layout="wide",
    initial_sidebar_state="expanded"
)

# Custom CSS for UI polish
st.markdown("""
<style>
    .stApp {
        background-color: #0d1117;
        color: #c9d1d9;
    }
    .stTextInput input, .stTextArea textarea {
        background-color: #161b22 !important;
        color: #c9d1d9 !important;
        border: 1px solid #30363d !important;
    }
    .stChatMessage {
        background-color: transparent !important;
        border-bottom: 1px solid #21262d;
    }
    .stSidebar {
        background-color: #161b22;
        border-right: 1px solid #30363d;
    }
    h1, h2, h3 {
        color: #58a6ff !important;
        font-family: 'Inter', sans-serif;
    }
</style>
""", unsafe_allow_html=True)

st.title("🛡️ The Local Sentinel")
st.markdown("*Your Fully Private, Action-Oriented Research Agent (Llama 3.1 8B)*")

# Sidebar
with st.sidebar:
    st.header("GraphRAG Status")
    st.success("🟢 Knowledge Layer Active")
    st.success("🟢 FastMCP Action Layer Active")
    st.info("Indexed Areas:\n- AI History\n- Space Exploration\n- Quantum Computing\n- System Info")
    
    if st.button("Clear Chat Memory"):
        st.session_state.messages = []
        st.rerun()

# Initialize chat session state
if "messages" not in st.session_state:
    st.session_state.messages = [
        {"role": "assistant", "content": "Welcome back, Commander. I am The Local Sentinel. How can I assist your research today?"}
    ]

# Display chat messages
for message in st.session_state.messages:
    with st.chat_message(message["role"]):
        st.markdown(message["content"])

# User Input
if prompt := st.chat_input("Ask a question, or command the Sentinel to act..."):
    # Show user message
    st.session_state.messages.append({"role": "user", "content": prompt})
    with st.chat_message("user"):
        st.markdown(prompt)

    # Show agent response
    with st.chat_message("assistant"):
        with st.spinner("The Sentinel is thinking and using tools..."):
            try:
                # Run the SmolAgents orchestrator
                response = agent.run(prompt)
                st.markdown(response)
                st.session_state.messages.append({"role": "assistant", "content": response})
            except Exception as e:
                error_msg = f"An error occurred during execution: {str(e)}"
                st.error(error_msg)
                st.session_state.messages.append({"role": "assistant", "content": error_msg})
