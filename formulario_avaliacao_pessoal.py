# formulario_avaliacao_pessoal.py
import streamlit as st
import pandas as pd
from datetime import datetime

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
        /* Remoção de elementos do Streamlit Cloud */
        div[data-testid="stHeader"], div[data-testid="stDecoration"] {{
            visibility: hidden; height: 0%; position: fixed;
        }}
        
        /* Código para futuro botão ping (já preparado) */
        #autoclick-div {{
            display: none !important; 
        }}
        
        footer {{ visibility: hidden; height: 0%; }}
        /* Estilos gerais */
        .stApp {{ background-color: {COLOR_BACKGROUND}; color: {COLOR_TEXT_DARK}; }}
        h1, h2, h3 {{ color: {COLOR_TEXT_DARK}; }}
        /* Cabeçalho customizado */
        .stApp > header {{
            background-color: {COLOR_PRIMARY}; padding: 1rem;
            border-bottom: 5px solid {COLOR_TEXT_DARK};
        }}
        /* Card de container */
        div.st-emotion-cache-1r4qj8v {{
             background-color: #f0f2f6; border-left: 5px solid {COLOR_PRIMARY};
             border-radius: 5px; padding: 1.5rem; margin-top: 1rem;
             margin-bottom: 1.5rem; box-shadow: 0 4px 6px rgba(0, 0, 0, 0.1);
        }}
        /* Inputs e Labels */
        div[data-testid="textInputRootElement"] > label,
        div[data-testid="stTextArea"] > label,
        div[data-testid="stRadioGroup"] > label {{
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
        /* Botões de rádio (Likert) responsivos */
        div[data-testid="stRadio"] > div {{
            display: flex; flex-wrap: wrap; justify-content: flex-start;
        }}
        div[data-testid="stRadio"] label {{
            margin-right: 1.2rem; margin-bottom: 0.5rem; color: {COLOR_TEXT_DARK};
        }}
        /* Botão de Finalizar */
        .stButton button {{
            background-color: {COLOR_PRIMARY}; color: white; font-weight: bold;
            padding: 0.75rem 1.5rem; border-radius: 8px; border: none;
        }}
        .stButton button:hover {{
            background-color: {COLOR_TEXT_DARK}; color: white;
        }}
    </style>
""", unsafe_allow_html=True)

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
    
    # Importações necessárias para segurança de link
    import urllib.parse
    import hmac
    import hashlib
    from datetime import datetime, time

    # --- Lógica de Verificação da URL (Preparada para Futuro) ---
    # Por enquanto, usamos valores padrão para teste
    org_coletora_valida = "Instituto Wedja de Socionomia"
    link_valido = True 
    
    # Se você já tiver a chave secreta configurada, pode descomentar este bloco depois
    try:
        query_params = st.query_params
        org_encoded_from_url = query_params.get("org")
        exp_from_url = query_params.get("exp")
        sig_from_url = query_params.get("sig")
        
        if org_encoded_from_url and exp_from_url and sig_from_url:
             # Lógica de validação real iria aqui
             pass 
    except Exception:
        pass
    # -----------------------------------------------------------

    col1_form, col2_form = st.columns(2)
    
    with col1_form:
        nome_completo = st.text_input("Nome Completo:", key="input_nome")
        contato = st.text_input("Contato (Email/Telefone):", key="input_contato")
        funcao_cargo = st.text_input("Função/Cargo:", key="input_cargo")

    with col2_form:
        # Data de nascimento usando st.date_input
        data_nascimento = st.date_input(
            "Data de Nascimento:",
            min_value=datetime(1900, 1, 1),
            max_value=datetime.now(),
            format="DD/MM/YYYY"
        )
        area_empresa = st.text_input("Área/Empresa:", key="input_empresa")
        
        # Campo de Organização Coletora (Fixo/Não Editável)
        organizacao_coletora = st.text_input(
            "Organização Coletora:", 
            value=org_coletora_valida, 
            disabled=True
        )

# --- BLOQUEIO DO FORMULÁRIO SE O LINK FOR INVÁLIDO ---
if not link_valido:
    st.error("Acesso ao formulário bloqueado. O link é inválido, expirou ou foi adulterado.")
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


# --- LÓGICA DO QUESTIONÁRIO (BACK-END) ---
@st.cache_data
def carregar_itens():
    # Lista de campos solicitados (Dimensão, Item)
    # Como não há "Item" específico além do nome do campo, usamos o mesmo nome.
    data = [
        ('Dimensões Pessoais', 'Físico'),
        ('Dimensões Pessoais', 'Financeiro'),
        ('Dimensões Pessoais', 'Parentais'),
        ('Dimensões Pessoais', 'Amigos'),
        ('Dimensões Pessoais', 'Linhagem Familiar'),
        ('Dimensões Pessoais', 'Processos de Vida'),
        ('Dimensões Pessoais', 'Espiritual'),
        ('Dimensões Pessoais', 'Profissional'),
        ('Dimensões Pessoais', 'Conjugais'),
        ('Dimensões Pessoais', 'Subordinados'),
        ('Dimensões Pessoais', 'Social'),
        ('Dimensões Pessoais', 'Princípios Éticos'),
        ('Dimensões Pessoais', 'Sentimento'),
        ('Dimensões Pessoais', 'Intelectual'),
        ('Dimensões Pessoais', 'Filhos'),
        ('Dimensões Pessoais', 'Parceiros'),
        ('Dimensões Pessoais', 'Institucional'),
        ('Dimensões Pessoais', 'Finitude'),
    ]
    df = pd.DataFrame(data, columns=["Bloco", "Item"])
    return df

# --- INICIALIZAÇÃO E FORMULÁRIO DINÂMICO ---
df_itens = carregar_itens()
if 'respostas' not in st.session_state:
    st.session_state.respostas = {}

st.subheader("Avaliação por Dimensão")
def registrar_resposta(item_id, key):
    st.session_state.respostas[item_id] = st.session_state[key]

# Loop simplificado para gerar os campos
for _, row in df_itens.iterrows():
    item_nome = row["Item"]
    widget_key = f"radio_{item_nome}"
    
    # Cria um container visual para cada pergunta
    with st.container():
        st.write(f"**{item_nome}**")
        st.radio(
            label="Selecione uma nota de 1 a 5:", # Label oculta visualmente mas necessária para acessibilidade
            options=["N/A", 1, 2, 3, 4, 5],
            horizontal=True, 
            key=widget_key,
            on_change=registrar_resposta, 
            args=(item_nome, widget_key),
            label_visibility="collapsed" # Esconde o label repetitivo "Selecione..."
        )
        st.markdown("---") # Separador visual entre itens


# --- VALIDAÇÃO E BOTÃO DE FINALIZAR ---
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

# --- BOTÃO DE FINALIZAR ---
if st.button("Finalizar e Enviar Respostas", type="primary", disabled=botao_desabilitado):
    st.subheader("Enviando Respostas...")
    
    # Simulação de processamento de dados (para teste local)
    respostas_list = []
    for _, row in df_itens.iterrows():
        item_nome = row['Item']
        resposta_usuario = st.session_state.respostas.get(item_nome)
        respostas_list.append({
            "Item": item_nome,
            "Resposta": resposta_usuario if resposta_usuario is not None else "N/A"
        })
    
    dfr = pd.DataFrame(respostas_list)
    
    # Aqui entrará a lógica de conexão com Google Sheets futuramente
    # Por enquanto, apenas mostramos sucesso
    with st.spinner("Processando dados (Simulação)..."):
        import time
        time.sleep(1) # Simula envio
        st.success("Formulário preenchido com sucesso! (Modo de Teste)")
        st.write("Dados que seriam enviados:")
        st.dataframe(dfr)
        
        # Exibe dados de identificação coletados
        st.write("Identificação:")
        st.json({
            "Nome": nome_completo,
            "Nascimento": data_nascimento.strftime('%d/%m/%Y'),
            "Contato": contato,
            "Área/Empresa": area_empresa,
            "Cargo": funcao_cargo,
            "Org. Coletora": organizacao_coletora
        })
        
        st.balloons()

# --- BOTÃO INVISÍVEL PARA PINGER ---
placeholder = st.empty()
with placeholder:
    st.markdown('<div id="autoclick-div">', unsafe_allow_html=True) 
    if st.button("Ping Button", key="autoclick_button"):
        print("Ping button clicked by automation.")
    st.markdown('</div>', unsafe_allow_html=True)