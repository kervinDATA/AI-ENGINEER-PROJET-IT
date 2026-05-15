import os
import sys
import streamlit as st

# Sécurité pour inclure la racine du projet dans le PYTHONPATH de Streamlit
sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "..")))

from data.agent.orchestrator import ITSupportAgent

# Configuration de la page
st.set_page_config(page_title="ITSM Smart Agent", page_icon="🤖", layout="centered")

st.title("🤖 Assistant Analytique & Support IT")
st.subheader("Pipeline RAG Hybride Gouverné")
st.markdown("Posez vos questions sur l'état du parc informatique, les incidents récents ou les statistiques de performance SLA.")

# Initialisation de l'agent (mis en cache pour éviter de recharger le modèle d'embedding)
@st.cache_resource
def load_agent():
    return ITSupportAgent()

try:
    agent = load_agent()
    st.success("🚀 Agent connecté aux zones Gold (DuckDB) et Vectorielle (Qdrant).")
except Exception as e:
    st.error(f"Erreur d'initialisation de l'agent : {str(e)}")
    st.stop()

# Initialisation de l'historique des discussions
if "messages" not in st.session_state:
    st.session_state.messages = []

# Affichage des messages de l'historique
for message in st.session_state.messages:
    with st.chat_message(message["role"]):
        st.markdown(message["content"])

# Zone de saisie utilisateur
if user_query := st.chat_input("Ex: Quel est le taux de conformité SLA de la catégorie Réseau ?"):
    # Affichage du message utilisateur
    with st.chat_message("user"):
        st.markdown(user_query)
    st.session_state.messages.append({"role": "user", "content": user_query})

    # Génération de la réponse de l'agent
    with st.chat_message("assistant"):
        with st.spinner("L'agent interroge le Lakehouse et la base vectorielle..."):
            try:
                # Appel à notre orchestrateur RAG
                response = agent.answer_question(user_query)
                st.markdown(response)
                st.session_state.messages.append({"role": "assistant", "content": response})
            except Exception as e:
                st.error(f"Une erreur est survenue lors de la génération : {str(e)}")
