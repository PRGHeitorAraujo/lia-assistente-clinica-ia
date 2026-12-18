"""Interface de chat da Lia em Streamlit. Rode com: streamlit run src/app.py"""

import streamlit as st

from agente import AgenteLia

st.set_page_config(page_title="Lia - Clínica Vida+", page_icon="🩺")
st.title("🩺 Lia, assistente da Clínica Vida+")
st.caption("Protótipo do Lab DIO. Dados fictícios. A Lia não dá orientação médica.")


@st.cache_resource
def carregar_agente():
    return AgenteLia()


agente = carregar_agente()
modo = "IA generativa (LLM)" if agente.cliente_llm else "offline (respostas direto da base)"
st.sidebar.markdown(f"**Modo:** {modo}")
st.sidebar.markdown("Experimente perguntar:")
for exemplo in ["Qual o preparo do exame de glicemia?", "Vocês aceitam Unimed?",
                "Quanto custa a consulta de cardiologia?", "Como cancelo minha consulta?"]:
    st.sidebar.markdown(f"- {exemplo}")

if "mensagens" not in st.session_state:
    st.session_state.mensagens = [
        {"role": "assistant",
         "content": "Oi! Sou a Lia 😊 Posso ajudar com agendamento, convênios, valores e preparo de exames."}
    ]

for msg in st.session_state.mensagens:
    st.chat_message(msg["role"]).write(msg["content"])

if pergunta := st.chat_input("Digite sua dúvida"):
    st.chat_message("user").write(pergunta)
    historico = st.session_state.mensagens[1:]
    resultado = agente.responder(pergunta, historico)
    st.session_state.mensagens.append({"role": "user", "content": pergunta})
    st.session_state.mensagens.append({"role": "assistant", "content": resultado["resposta"]})
    with st.chat_message("assistant"):
        st.write(resultado["resposta"])
        if resultado["fontes"]:
            st.caption("Fontes: " + ", ".join(resultado["fontes"]))
