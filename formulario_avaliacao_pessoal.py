# app_avaliacao_pessoal_v2.py
import streamlit as st
import pandas as pd
from datetime import datetime
import gspread
import hashlib
import urllib.parse
import hmac

# --- PALETA DE CORES E CONFIGURAÇÃO DA PÁGINA ---
COLOR_PRIMARY = "#70D1C6"
COLOR_TEXT_DARK = "#333333"
COLOR_BACKGROUND = "#FFFFFF"

st.set_page_config(
    page_title="Formulário de Avaliação Pessoal",
    layout="wide"
)

# --- CSS CUSTOMIZADO ---
st.markdown(f"""
    <style>
        div[data-testid="stHeader"], div[data-testid="stDecoration"] {{
            visibility: hidden; height: 0%; position: fixed;
        }}
        
        #autoclick-div {{
            display: none !important; 
        }}
        
        footer {{ visibility: hidden; height: 0%; }}
        .stApp {{ background-color: {COLOR_BACKGROUND}; color: {COLOR_TEXT_DARK}; }}
        h1, h2, h3 {{ color: {COLOR_TEXT_DARK}; }}
        .stApp > header {{
            background-color: {COLOR_PRIMARY}; padding: 1rem;
            border-bottom: 5px solid {COLOR_TEXT_DARK};
        }}
        div.st-emotion-cache-1r4qj8v {{
             background-color: #f0f2f6; border-left: 5px solid {COLOR_PRIMARY};
             border-radius: 5px; padding: 1.5rem; margin-top: 1rem;
             margin-bottom: 1.5rem; box-shadow: 0 4px 6px rgba(0, 0, 0, 0.1);
        }}
        div[data-testid="textInputRootElement"] > label,
        div[data-testid="stTextArea"] > label,
        div[data-testid="stRadioGroup"] > label, 
        div[data-testid="stDateInput"] > label {{
            color: {COLOR_TEXT_DARK}; font-weight: 600;
        }}
        div[data-testid="stTextInput"] input,
        div[data-testid="stNumberInput"] input,
        div[data-testid="stSelectbox"] > div,
        div[data-testid="stDateInput"] input {{
            border: 1px solid #cccccc;
            border-radius: 5px;
            background-color: #FFFFFF;
        }}
        .streamlit-expanderHeader {{
            background-color: {COLOR_PRIMARY}; color: white; font-size: 1.2rem;
            font-weight: bold; border-radius: 8px; margin-top: 1rem;
            padding: 0.75rem 1rem; border: none; box-shadow: 0 2px 4px rgba(0, 0, 0, 0.1);
        }}
        .stButton button {{
            background-color: {COLOR_PRIMARY}; color: white; font-weight: bold;
            padding: 0.75rem 1.5rem; border-radius: 8px; border: none;
        }}
    </style>
""", unsafe_allow_html=True)

# --- CONEXÃO COM GOOGLE SHEETS (COM CACHE) ---
@st.cache_resource
def connect_to_gsheet():
    try:
        creds_dict = dict(st.secrets["google_credentials"])
        creds_dict['private_key'] = creds_dict['private_key'].replace('\\n', '\n')
        
        gc = gspread.service_account_from_dict(creds_dict)
        
        # ##### NOME DA PLANILHA E ABA ATUALIZADOS #####
        spreadsheet = gc.open("formularios_pessoais") 
        return spreadsheet.worksheet("pontos_conexao") 
    except Exception as e:
        st.error(f"Erro ao conectar com o Google Sheets: {e}")
        return None

ws_respostas = connect_to_gsheet()

if ws_respostas is None:
    st.error("Não foi possível conectar à aba 'pontos_conexao' da planilha 'formularios_pessoais'.")
    st.stop()

# --- CABEÇALHO DA APLICAÇÃO ---
col1, col2 = st.columns([1, 4])
with col1:
    try:
        st.image("logo_wedja.jpg", width=120)
    except FileNotFoundError:
        st.warning("Logo 'logo_wedja.jpg' não encontrada.")
with col2:
    st.markdown(f"""
    <div style="display: flex; align-items: center; height: 100%;">
        <h1 style='color: {COLOR_TEXT_DARK}; margin: 0; padding: 0;'>FORMULÁRIO DE AVALIAÇÃO PESSOAL</h1>
    </div>
    """, unsafe_allow_html=True)

# --- SEÇÃO DE IDENTIFICAÇÃO ---
with st.container(border=True):
    st.markdown("<h3 style='text-align: center;'>Identificação</h3>", unsafe_allow_html=True)
    
    # --- Lógica de Verificação da URL ---
    org_coletora_valida = "Instituto Wedja de Socionomia"
    link_valido = False 

    try:
        query_params = st.query_params
        org_encoded_from_url = query_params.get("org")
        exp_from_url = query_params.get("exp")
        sig_from_url = query_params.get("sig")
        
        if org_encoded_from_url and exp_from_url and sig_from_url:
            org_decoded = urllib.parse.unquote(org_encoded_from_url)
            secret_key = st.secrets["LINK_SECRET_KEY"].encode('utf-8')
            message = f"{org_decoded}|{exp_from_url}".encode('utf-8')
            calculated_sig = hmac.new(secret_key, message, hashlib.sha256).hexdigest()
            
            if hmac.compare_digest(calculated_sig, sig_from_url):
                timestamp_validade = int(exp_from_url)
                timestamp_atual = int(datetime.now().timestamp())
                
                if timestamp_atual <= timestamp_validade:
                    link_valido = True
                    org_coletora_valida = org_decoded
                else:
                    st.error("Link Expirado.")
            else:
                st.error("Link inválido ou adulterado.")
        else:
             if not (org_encoded_from_url or exp_from_url or sig_from_url):
                 link_valido = True
             else:
                 st.error("Link inválido.")
    except Exception:
        link_valido = False
    # -----------------------------------

    col1_form, col2_form = st.columns(2)
    
    with col1_form:
        nome_completo = st.text_input("Nome Completo:", key="input_nome")
        data_nascimento = st.date_input(
            "Data de Nascimento:",
            min_value=datetime(1900, 1, 1),
            max_value=datetime.now(),
            format="DD/MM/YYYY"
        )
        contato = st.text_input("Contato (Email/Telefone):", key="input_contato")

    with col2_form:
        area_empresa = st.text_input("Área/Empresa:", key="input_empresa")
        funcao_cargo = st.text_input("Função/Cargo:", key="input_cargo")
        # Campo de Organização Coletora (usado para gerar o ID)
        st.text_input("Organização Coletora:", value=org_coletora_valida, disabled=True)

if not link_valido:
    st.error("Acesso bloqueado.")
    st.stop()

# --- INSTRUÇÕES ---
with st.expander("Ver Orientações aos Respondentes", expanded=True):
    st.info(
        """
        - **Escala de Avaliação 1–5:** Por favor, avalie cada aspecto da sua vida ou contexto profissional.
        - **1** = Muito Baixo / Insatisfatório
        - **5** = Muito Alto / Plenamente Satisfatório
        - Use o julgamento mais sincero possível.
        """
    )

# --- LÓGICA DO QUESTIONÁRIO ---
@st.cache_data
def carregar_itens():
    # Lista exata na ordem solicitada
    data = [
        'Físico', 'Financeiro', 'Parentais', 'Amigos', 'Linhagem Familiar',
        'Processos de Vida', 'Espiritual', 'Profissional', 'Conjugais',
        'Subordinados', 'Social', 'Princípios Éticos', 'Sentimento',
        'Intelectual', 'Filhos', 'Parceiros', 'Institucional', 'Finitude'
    ]
    df = pd.DataFrame(data, columns=["Item"])
    return df

# --- FORMULÁRIO DINÂMICO ---
df_itens = carregar_itens()
if 'respostas' not in st.session_state:
    st.session_state.respostas = {}

st.subheader("Avaliação por Dimensão")

def registrar_resposta(item_id, key):
    st.session_state.respostas[item_id] = st.session_state[key]

for _, row in df_itens.iterrows():
    item_nome = row["Item"]
    widget_key = f"radio_{item_nome}"
    
    with st.container():
        st.write(f"**{item_nome}**")
        st.radio(
            label=f"Nota para {item_nome}",
            options=["N/A", 1, 2, 3, 4, 5],
            horizontal=True, 
            key=widget_key,
            on_change=registrar_resposta, 
            args=(item_nome, widget_key),
            label_visibility="collapsed"
        )
        st.markdown("---")

# --- VALIDAÇÃO E ENVIO ---
respostas_validas_contadas = 0
if 'respostas' in st.session_state:
    for resposta in st.session_state.respostas.values():
        if resposta is not None and resposta != "N/A":
            respostas_validas_contadas += 1

total_perguntas = len(df_itens)
limite_respostas = total_perguntas / 2
botao_desabilitado = respostas_validas_contadas <= limite_respostas

if botao_desabilitado:
    st.warning(f"Responda mais de 50% das perguntas (excluindo 'N/A') para habilitar o envio. ({respostas_validas_contadas}/{total_perguntas} válidas)")

if st.button("Finalizar e Enviar Respostas", type="primary", disabled=botao_desabilitado):
    st.subheader("Enviando Respostas...")
    
    with st.spinner("Enviando dados para a planilha..."):
        try:
            timestamp_str = datetime.now().isoformat(timespec="seconds")
            
            # Gera ID da Organização
            nome_limpo = org_coletora_valida.strip().upper()
            id_organizacao = hashlib.md5(nome_limpo.encode('utf-8')).hexdigest()[:8].upper()
            
            # Coleta as respostas na ordem exata das colunas solicitadas
            # As chaves do session_state devem bater com os nomes na lista carregar_itens
            valores_dimensoes = []
            lista_dimensoes = [
                'Físico', 'Financeiro', 'Parentais', 'Amigos', 'Linhagem Familiar',
                'Processos de Vida', 'Espiritual', 'Profissional', 'Conjugais',
                'Subordinados', 'Social', 'Princípios Éticos', 'Sentimento',
                'Intelectual', 'Filhos', 'Parceiros', 'Institucional', 'Finitude'
            ]
            
            for dim in lista_dimensoes:
                val = st.session_state.respostas.get(dim)
                valores_dimensoes.append(val if val is not None else "N/A")

            # Monta a linha de dados na ordem exata solicitada
            dados_envio = [
                timestamp_str,                  # Timestamp
                id_organizacao,                 # ID_FORMULARIO
                nome_completo,                  # NOME_COMPLETO
                data_nascimento.strftime('%d/%m/%Y'), # DATA_NASC
                contato,                        # CONTATO
                area_empresa,                   # AREA_EMPRESA
                funcao_cargo                    # FUNCAO
            ] + valores_dimensoes               # 18 Colunas de Dimensões

            # Envia para o Google Sheets
            ws_respostas.append_row(dados_envio, value_input_option='USER_ENTERED')
            
            st.success("Formulário enviado com sucesso!")
            st.balloons()
            
        except Exception as e:
            st.error(f"Erro ao enviar dados para a planilha: {e}")

# --- BOTÃO INVISÍVEL PARA PINGER ---
placeholder = st.empty()
with placeholder.container():
    st.markdown('<div id="autoclick-div">', unsafe_allow_html=True) 
    if st.button("Ping Button", key="autoclick_button"):
        print("Ping button clicked by automation.")
    st.markdown('</div>', unsafe_allow_html=True)