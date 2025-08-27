import streamlit as st
from data.data_manager import DataManager
from ui.dashboard import Dashboard
import numpy as np
import pandas as pd
import os

# Afegir import per al DriveBackend
from data.drive_backend import DriveBackend

st.set_page_config(page_title="APP DE MANAGEMENT DE FACTURES I GASTOS", layout="wide")

# Flow d'autenticació amb Google: si l'usuari s'autentica, es crea DriveBackend i es passa al DataManager
st.title("APP DE MANAGEMENT DE FACTURES I GASTOS")

if 'authenticated' not in st.session_state:
    st.session_state['authenticated'] = False

with st.sidebar:
    st.header("Inicia sessió")
    if not st.session_state['authenticated']:
        st.markdown("Per a continuar, autentica't amb Google Drive (OAuth). Això obrirà un navegador per iniciar sessió.")
        credentials_file = st.file_uploader("Carrega el fitxer 'credentials.json' (Client OAuth) per primer ús, opcional si ja existeix token.json", type=['json'])
        if credentials_file is not None:
            # Desa el fitxer credentials.json localment
            creds_path = os.path.join(os.getcwd(), 'credentials.json')
            with open(creds_path, 'wb') as f:
                f.write(credentials_file.read())
            st.success("credentials.json carregat. Prem 'Autentica amb Google' per obtenir token.")
        if st.button("Autentica amb Google"):
            try:
                drive_backend = DriveBackend(credentials_path='credentials.json', token_path='token.json')
                st.session_state['authenticated'] = True
                st.session_state['drive_backend_initialized'] = True
                st.success("Autenticat correctament a Google Drive")
            except Exception as e:
                st.error(f"Error autenticant a Google Drive: {e}")
                st.session_state['authenticated'] = False
    else:
        st.success("Sessió activa amb Google Drive")
        if st.button("Tanca sessió (elimina token local)" ):
            try:
                if os.path.exists('token.json'):
                    os.remove('token.json')
                st.session_state['authenticated'] = False
                st.success("Sessió tancada. Torna a autenticar si cal.")
            except Exception as e:
                st.error(f"No s'ha pogut tancar sessió: {e}")

# Inicialitza el backend Drive si hi ha sessió
drive_backend = None
if st.session_state.get('authenticated'):
    try:
        drive_backend = DriveBackend(credentials_path='credentials.json', token_path='token.json')
    except Exception as e:
        st.error(f"No s'ha pogut inicialitzar DriveBackend: {e}")

# Passa el drive_backend al DataManager (si és None, s'usa fallback local)
data_manager = DataManager(drive_backend=drive_backend)
dashboard = Dashboard(data_manager)


uploaded_file = st.file_uploader("Carrega un fitxer .txt, .pdf o imatge", type=["txt", "pdf", "png", "jpg", "jpeg"])
file_type = None
if uploaded_file is not None:
    file_type = uploaded_file.name.split('.')[-1].lower()
    if st.button("Processa fitxer"):
        try:
            data_manager.load_data_from_any(uploaded_file, file_type)
            st.success(f"Fitxer {file_type.upper()} carregat i processat!")
            # Després de processar, esborra el fitxer de la memòria per evitar reprocessament
            uploaded_file = None
        except RuntimeError as e:
            st.error(str(e))

st.header("GESTIÓ I EDICIÓ DE DADES")
# Si estem autenticats, mostrem la info del Drive
if drive_backend:
    st.info("Les dades s'emmagatzemen al teu Google Drive, dins la carpeta Daily_App/Registro_usuario.csv")

data_manager.edit_data()

dashboard.show()