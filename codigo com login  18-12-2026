import streamlit as st
import requests
from bs4 import BeautifulSoup
import pandas as pd
from datetime import datetime
from zoneinfo import ZoneInfo
import unicodedata
import json
import os
import hmac
import hashlib

st.set_page_config(
    page_title="Gestor de ServiceDesk",
    page_icon="📈​",
    layout="wide"
)

# ==============================
# AUTENTICAÇÃO DO PAINEL (GATE)
# ==============================
def _hash_senha(senha: str, salt: str) -> str:
    return hashlib.pbkdf2_hmac(
        "sha256",
        senha.encode("utf-8"),
        salt.encode("utf-8"),
        200_000,
    ).hex()

def exigir_login() -> bool:
    if st.session_state.get("auth_ok"):
        return True

    st.title("🔒 Login — Gestor de ServiceDesk")
    with st.form("login_form"):
        usuario = st.text_input("Usuário").strip()
        senha = st.text_input("Senha", type="password")
        entrar = st.form_submit_button("Entrar", type="primary")

    if not entrar:
        return False

    tentativas = st.session_state.get("login_tentativas", 0)
    if tentativas >= 5:
        st.error("Muitas tentativas inválidas nesta sessão. Recarregue a página.")
        return False

    usuarios = st.secrets.get("painel_auth", {})
    cfg = usuarios.get(usuario)
    if cfg and cfg.get("salt") and cfg.get("hash"):
        hash_esperado = "".join(str(cfg["hash"]).split())
        salt_esperado = "".join(str(cfg["salt"]).split())
        if hmac.compare_digest(_hash_senha(senha, salt_esperado), hash_esperado):
            st.session_state["auth_ok"] = True
            st.session_state["auth_user"] = usuario
            st.session_state["login_tentativas"] = 0
            st.rerun()

    st.session_state["login_tentativas"] = tentativas + 1
    st.error("Usuário ou senha inválidos.")
    return False

if not exigir_login():
    st.stop()

# ==============================
# CONFIG
# ==============================

LOGIN_URL = "https://pabx.evence.com.br/login"
MONITOR_URL = "https://pabx.evence.com.br/callcenter/monitoramentoAgentes/detalhes?agentes=46,47,49,50,51,53"

KANBAN_LOGIN_URL = "https://kanban.interativanet.com.br/?controller=AuthController&action=check"
KANBAN_URL = "https://kanban.interativanet.com.br/?controller=ProjectOverviewController&action=show&project_id=1&search=status%3Aopen"

EMAIL = st.secrets["EMAIL"]
SENHA = st.secrets["SENHA"]

KANBAN_USER = st.secrets["KANBAN_USER"]
KANBAN_PASS = st.secrets["KANBAN_PASS"]

TAREFAS_FILE = "tarefas_pendentes.json"
HTTP_TIMEOUT = 4
MAX_HISTORICO = 300

# ==============================
# CONTROLE DE ATUALIZAÇÃO (BARRA LATERAL)
# ==============================
st.sidebar.header("⚙️ Configurações")
st.sidebar.caption(f"Usuário: {st.session_state.get('auth_user', '')}")
if st.sidebar.button("🚪 Sair"):
    st.session_state.clear()
    st.rerun()

refresh_rate = st.sidebar.slider(
    "Tempo de atualização (segundos)",
    min_value=10,
    max_value=300,
    value=30,
    step=5
)

# ==============================
# CSS NOC (VISUAL PROFISSIONAL)
# ==============================
st.markdown("""
<style>
body {
    background-color: #0e1117;
    color: white;
}

/* CARD  */
.small-card {
    padding: 26px;
    border-radius: 8px;
    text-align: center;
    font-size: 20px;
    font-weight: bold;
    line-height: 1.2;
}

.green { background-color: #16a34a; }
.red { background-color: #dc2626; }
.yellow { background-color: #eab308; }

.title {
    text-align: center;
    font-size: 32px;
    font-weight: bold;
    margin-bottom: 20px;
}

/* CONTAINER DE TAREFA ESTILIZADO */
.kanban-box {
    background: #1e293b;
    border-left: 5px solid #3b82f6;
    border-radius: 8px;
    padding: 10px 16px;
    margin-bottom: 8px;
    display: flex;
    align-items: center;
    justify-content: space-between;
    color: white;
    font-size: 15px;
    min-height: 48px;
    box-sizing: border-box;
}

/* ESTILIZAÇÃO DOS BOTOES INTERNOS DO CARD */
.kanban-actions {
    display: flex;
    align-items: center;
    gap: 12px;
}

.btn-icon-action {
    background: transparent;
    border: none;
    color: white;
    font-size: 18px;
    cursor: pointer;
    padding: 0;
    margin: 0;
    line-height: 1;
    text-decoration: none;
    transition: transform 0.1s ease;
}

.btn-icon-action:hover {
    transform: scale(1.2);
}
</style>
""", unsafe_allow_html=True)

# ==============================
# SISTEMA DE ÁUDIO CORRIGIDO
# ==============================
def renderizar_botao_audio():
    audio_url = "https://notificationsounds.com/storage/sounds/file-sounds-1150-pristine.mp3"
    tocar_agora = "true" if st.session_state.get("play_alert", False) else "false"

    sound_html = f"""
    <div style="display: flex; justify-content: flex-end; align-items: center; height: 40px;">
        <button id="btn-ativar-som" onclick="testarEAtivarSom()" style="
            background:#2563eb;
            color:white;
            border:none;
            border-radius:8px;
            height:40px;
            font-weight:600;
            padding:0 18px;
            cursor:pointer;
        ">🔊 Ativar & Testar Som</button>
    </div>

    <audio id="notif-sound" src="{audio_url}" preload="auto"></audio>

    <script>
        var audio = document.getElementById('notif-sound');
        var deveTocarAutomatico = {tocar_agora};

        function testarEAtivarSom() {{
            if (audio) {{
                audio.volume = 1.0;
                audio.play()
                    .then(function() {{
                        alert("✅ Excelente! Som do painel ativado e autorizado com sucesso.");
                    }})
                    .catch(function(err) {{
                        alert("❌ Erro ao ativar o som. Verifique se o volume do computador está ligado.");
                    }});
            }}
        }}

        if (deveTocarAutomatico && audio) {{
            audio.volume = 1.0;
            audio.play().catch(function(e) {{
                console.log("Autoplay bloqueado pelo navegador.");
            }});
        }}
    </script>
    """
    st.components.v1.html(sound_html, height=50)

# ==============================
# PERSISTÊNCIA DAS TAREFAS
# ==============================
def carregar_tarefas_salvas():
    if os.path.exists(TAREFAS_FILE):
        try:
            with open(TAREFAS_FILE, "r", encoding="utf-8") as f:
                return json.load(f)
        except Exception:
            return {}
    return {}

def salvar_tarefas(tarefas):
    try:
        with open(TAREFAS_FILE, "w", encoding="utf-8") as f:
            json.dump(tarefas, f, indent=4, ensure_ascii=False)
    except Exception:
        pass

# ==============================
# UTILS
# ==============================
def remover_acentos(txt):
    return ''.join(
        c for c in unicodedata.normalize('NFD', txt)
        if unicodedata.category(c) != 'Mn'
    )

def sessao_pabx_valida(html_text, final_url):
    if not html_text or final_url == LOGIN_URL or "login" in final_url.lower():
        return False
    soup = BeautifulSoup(html_text, "html.parser")
    if soup.find("input", {"name": "senha"}) or soup.find("input", {"name": "login"}):
        return False
    return soup.find("table") is not None

def sessao_kanban_valida(html_text, final_url):
    if not html_text or "AuthController" in final_url or "action=login" in final_url:
        return False
    soup = BeautifulSoup(html_text, "html.parser")
    if soup.find("input", {"name": "password"}) and soup.find("input", {"name": "username"}):
        return False
    return True

# ==============================
# LOGINS E SCRAPING
# ==============================
def login():
    session = requests.Session()
    try:
        r = session.get(LOGIN_URL, timeout=HTTP_TIMEOUT)
        r.raise_for_status()
        soup = BeautifulSoup(r.text, "html.parser")
        token_el = soup.find("input", {"name": "_token"})
        if not token_el or not token_el.get("value"):
            return None

        payload = {
            "login": EMAIL,
            "senha": SENHA,
            "_token": token_el["value"]
        }
        res = session.post(LOGIN_URL, data=payload, timeout=HTTP_TIMEOUT)
        res.raise_for_status()
        if res.url == LOGIN_URL:
            return None
        return session
    except Exception:
        return None

def login_kanban():
    session = requests.Session()
    try:
        r = session.get(
            "https://kanban.interativanet.com.br/?controller=AuthController&action=login",
            timeout=HTTP_TIMEOUT
        )
        r.raise_for_status()
        soup = BeautifulSoup(r.text, "html.parser")
        csrf_token = soup.find("input", {"name": "csrf_token"})

        payload = {
            "username": KANBAN_USER,
            "password": KANBAN_PASS
        }

        if csrf_token and csrf_token.get("value"):
            payload["csrf_token"] = csrf_token["value"]

        res = session.post(KANBAN_LOGIN_URL, data=payload, timeout=HTTP_TIMEOUT)
        res.raise_for_status()
        if not sessao_kanban_valida(res.text, res.url):
            return None
        return session
    except Exception:
        return None

def _normalizar_agente_plantao(nome):
    return " ".join(nome.split())

def _parse_agentes(html_text):
    soup = BeautifulSoup(html_text, "html.parser")
    tabela = soup.find("table")
    agentes = []

    if not tabela:
        return []

    for linha in tabela.find_all("tr"):
        cols = linha.find_all("td")
        if len(cols) >= 3:
            nome = cols[0].get_text(" ", strip=True).split("Última chamada")[0].strip()
            status_txt = remover_acentos(cols[2].get_text(strip=True).lower())

            if "pausa" in status_txt:
                status = "pausa"
            elif "ocupado" in status_txt or "falando" in status_txt:
                status = "ocupado"
            elif "livre" in status_txt:
                status = "livre"
            elif "indisponivel" in status_txt:
                status = "offline"
            else:
                status = "offline"

            if nome:
                agentes.append((_normalizar_agente_plantao(nome), status))
    return agentes

def get_agentes(session):
    if not session:
        session = login()
        st.session_state.session = session
        if not session:
            return [(_normalizar_agente_plantao(n), s) for n, s in st.session_state.get("ultimo_agentes", [])]

    try:
        r = session.get(MONITOR_URL, timeout=HTTP_TIMEOUT)
        r.raise_for_status()
        if not sessao_pabx_valida(r.text, r.url):
            st.session_state.session = None
            return [(_normalizar_agente_plantao(n), s) for n, s in st.session_state.get("ultimo_agentes", [])]

        agentes = _parse_agentes(r.text)
        st.session_state.ultimo_agentes = agentes
        return agentes
    except Exception:
        st.session_state.session = None
        return [(_normalizar_agente_plantao(n), s) for n, s in st.session_state.get("ultimo_agentes", [])]

@st.cache_data(ttl=30, show_spinner=False)
def login_e_get_status_whatsflux():
    login_api_url = "https://api.whatsflux.com.br/auth/login"
    users_api_url = "https://api.whatsflux.com.br/users"

    session = requests.Session()
    headers = {
        "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36",
        "Accept": "application/json, text/plain, */*",
        "Content-Type": "application/json;charset=UTF-8",
        "Referer": "https://app.whatsflux.com.br/login",
        "Origin": "https://app.whatsflux.com.br"
    }
    session.headers.update(headers)

    tecnicos_alvo = ["Leonardo", "Matheus", "Gabriel", "Ramon", "Thiago", "Vinicius"]
    status_tecnicos = {nome: "offline" for nome in tecnicos_alvo}

    try:
        email_whats = st.secrets["WHATSFLUX_EMAIL"]
        senha_whats = st.secrets["WHATSFLUX_SENHA"]
    except KeyError:
        return "Configure o Secrets (WHATSFLUX_EMAIL / WHATSFLUX_SENHA)", {}

    def normalizar(texto):
        if not texto:
            return ""
        return unicodedata.normalize('NFKD', texto).encode('ASCII', 'ignore').decode('ASCII').lower().strip()

    try:
        payload = {"email": email_whats, "password": senha_whats}
        res_login = session.post(login_api_url, json=payload, timeout=HTTP_TIMEOUT)

        if res_login.status_code not in [200, 201, 302]:
            return f"Falha Auth (HTTP {res_login.status_code})", {}

        dados_resposta = res_login.json()
        token = dados_resposta.get("token") or dados_resposta.get("access_token")
        if token:
            session.headers.update({"Authorization": f"Bearer {token}"})

        res_users = session.get(users_api_url, timeout=HTTP_TIMEOUT)
        if res_users.status_code in [401, 403]:
            res_login = session.post(login_api_url, json=payload, timeout=HTTP_TIMEOUT)
            if res_login.status_code in [200, 201, 302]:
                dados_resposta = res_login.json()
                token = dados_resposta.get("token") or dados_resposta.get("access_token")
                if token:
                    session.headers.update({"Authorization": f"Bearer {token}"})
                res_users = session.get(users_api_url, timeout=HTTP_TIMEOUT)

        if res_users.status_code != 200:
            return f"Erro API Users ({res_users.status_code})", {}

        resposta_json = res_users.json()
        dados_usuarios = resposta_json.get("users", [])

        for usuario in dados_usuarios:
            nome_usuario = usuario.get("name", "")
            is_online = usuario.get("online", False)
            nome_usuario_limpo = normalizar(nome_usuario)

            for tecnico in tecnicos_alvo:
                tecnico_limpo = normalizar(tecnico)
                if tecnico_limpo in nome_usuario_limpo and is_online:
                    status_tecnicos[tecnico] = "online"

        return "OK", status_tecnicos
    except requests.exceptions.Timeout:
        return "Timeout na conexão com WhatsFlux", {}
    except Exception as e:
        return f"Erro de Conexão ({str(e)[:20]})", {}

def _buscar_html_kanban(session_kb):
    r = session_kb.get(KANBAN_URL, timeout=HTTP_TIMEOUT)
    r.raise_for_status()
    if not sessao_kanban_valida(r.text, r.url):
        st.session_state.session_kanban = None
        return None
    return r.text

def atualizar_kanban(session_kb):
    """
    Sincroniza com o Kanban no intervalo definido sem duplicar tarefas e respeita as edições locais.
    """
    try:
        if not session_kb:
            session_kb = login_kanban()
            st.session_state.session_kanban = session_kb
            if not session_kb:
                return

        html_kanban = _buscar_html_kanban(session_kb)
        if not html_kanban:
            return

        soup = BeautifulSoup(html_kanban, "html.parser")
        atividades = soup.find_all("div", class_="activity-content")

        tarefas_atuais = st.session_state.tarefas_kanban.copy()
        houve_alteracao = False
        disparar_som = False

        for atividade in reversed(atividades):
            title_p = atividade.find("p", class_="activity-title")
            if not title_p:
                continue

            texto_acao = title_p.get_text(" ", strip=True)
            link_task = title_p.find("a")
            date_span = title_p.find("small", class_="activity-date")

            if not link_task or not date_span:
                continue

            task_id = link_task.get_text(strip=True)
            data_atividade = date_span.get_text(strip=True)

            desc_div = atividade.find("div", class_="activity-description")
            titulo_tarefa = desc_div.find("p", class_="activity-task-title").get_text(strip=True) if desc_div else "Sem título"

            if "criou a tarefa" in texto_acao:
                if task_id not in tarefas_atuais:
                    tarefas_atuais[task_id] = {
                        "titulo": titulo_tarefa,
                        "data_criacao": data_atividade,
                        "status": "Pendente"
                    }
                    houve_alteracao = True
                    disparar_som = True

            elif "finalizou a tarefa" in texto_acao:
                if task_id in tarefas_atuais:
                    del tarefas_atuais[task_id]
                    houve_alteracao = True

        if houve_alteracao:
            st.session_state.tarefas_kanban = tarefas_atuais
            salvar_tarefas(tarefas_atuais)
            if disparar_som:
                st.session_state.play_alert = True

    except requests.exceptions.Timeout:
        st.sidebar.warning("Timeout ao consultar o Kanban (tentará novamente no próximo ciclo).")
    except Exception as e:
        st.sidebar.error(f"Erro ao ler Kanban: {e}")

# ==============================
# INICIALIZAÇÃO DE VARIÁVEIS DE ESTADO
# ==============================
if "historico" not in st.session_state:
    st.session_state.historico = []

if "tarefas_kanban" not in st.session_state:
    st.session_state.tarefas_kanban = carregar_tarefas_salvas()

if "play_alert" not in st.session_state:
    st.session_state.play_alert = False

if "editando_id" not in st.session_state:
    st.session_state.editando_id = None

if "session" not in st.session_state:
    st.session_state.session = None

if "session_kanban" not in st.session_state:
    st.session_state.session_kanban = None

if "ultimo_sync_kanban" not in st.session_state:
    st.session_state.ultimo_sync_kanban = 0.0

if "ultimo_agentes" not in st.session_state:
    st.session_state.ultimo_agentes = []

# ==============================
# TRATAMENTO DE AÇÕES (EDITAR E EXCLUIR NO TOPO)
# ==============================
params = st.query_params

if "editar_tarefa" in params:
    st.session_state.editando_id = params["editar_tarefa"]
    st.query_params.clear()
    st.rerun()

if "deletar_tarefa" in params:
    task_id_to_del = params["deletar_tarefa"]
    tarefas_atuais = st.session_state.get("tarefas_kanban", {})
    if task_id_to_del in tarefas_atuais:
        del tarefas_atuais[task_id_to_del]
        salvar_tarefas(tarefas_atuais)
        st.session_state.tarefas_kanban = tarefas_atuais
    st.query_params.clear()
    st.rerun()

# ==============================
# RENDERIZAÇÃO DA PÁGINA COM AUTOATUALIZAÇÃO VIA FRAGMENT
# ==============================
st.markdown('<div class="title">📡 Gestor de ServiceDesk - Intercom</div>', unsafe_allow_html=True)

@st.fragment(run_every=refresh_rate)
def render_painel_monitoramento():
    if st.session_state.session is None:
        st.session_state.session = login()

    if st.session_state.session_kanban is None:
        st.session_state.session_kanban = login_kanban()

    session = st.session_state.session
    agentes = get_agentes(session)
    if not st.session_state.session:
        st.warning("⚠️ Falha ou timeout no login do PABX. Tentando reconectar automaticamente no próximo ciclo...")

    agora_ts = datetime.now().timestamp()
    if (agora_ts - st.session_state.ultimo_sync_kanban) >= refresh_rate:
        atualizar_kanban(st.session_state.session_kanban)
        st.session_state.ultimo_sync_kanban = agora_ts

    # Métricas
    livres = sum(1 for _, s in agentes if s == "livre")
    ocupados = sum(1 for _, s in agentes if s == "ocupado")
    pausa = sum(1 for _, s in agentes if s == "pausa")
    agora_br = datetime.now(ZoneInfo("America/Sao_Paulo"))

    st.session_state.historico.append({
        "time": agora_br,
        "livres": int(livres),
        "ocupados": int(ocupados),
        "pausa": int(pausa)
    })
    if len(st.session_state.historico) > MAX_HISTORICO:
        st.session_state.historico = st.session_state.historico[-MAX_HISTORICO:]

    # 1. CARDS DO TOPO
    col1, col2, col3 = st.columns(3)
    col1.markdown(f'<div class="small-card green">🟢 {livres}<br>Livres</div>', unsafe_allow_html=True)
    col2.markdown(f'<div class="small-card red">🔴 {ocupados}<br>Ocupados</div>', unsafe_allow_html=True)
    col3.markdown(f'<div class="small-card yellow">🟡 {pausa}<br>Pausa</div>', unsafe_allow_html=True)

    st.write("")

    # 2. GRÁFICO
    if st.session_state.historico:
        df_hist = pd.DataFrame(st.session_state.historico[-MAX_HISTORICO:])
        df_hist["time"] = pd.to_datetime(df_hist["time"], errors="coerce")
        df_hist = df_hist.dropna(subset=["time"]).sort_values("time")

        for col in ["livres", "ocupados", "pausa"]:
            if col not in df_hist.columns:
                df_hist[col] = 0

        df_hist[["livres", "ocupados", "pausa"]] = df_hist[["livres", "ocupados", "pausa"]].fillna(0).astype(int)

        grafico_melt = df_hist[["time", "livres", "ocupados", "pausa"]].melt(
            id_vars=["time"],
            value_vars=["livres", "ocupados", "pausa"],
            var_name="Status",
            value_name="Quantidade"
        )

        chart = {
            "data": grafico_melt,
            "mark": "line",
            "encoding": {
                "x": {
                    "field": "time",
                    "type": "temporal",
                    "title": "Horário"
                },
                "y": {
                    "field": "Quantidade",
                    "type": "quantitative",
                    "title": "Quantidade"
                },
                "color": {
                    "field": "Status",
                    "type": "nominal",
                    "scale": {
                        "domain": ["livres", "ocupados", "pausa"],
                        "range": [
                            "#16a34a",
                            "#dc2626",
                            "#eab308"
                        ]
                    },
                    "legend": {
                        "title": "Status"
                    }
                }
            }
        }

        st.vega_lite_chart(
            grafico_melt,
            chart,
            use_container_width=True
        )

    # 3. WHATSFLUX
    st.write("---")
    msg_retorno, status_whats = login_e_get_status_whatsflux()
    st.subheader("👥 Status do Suporte Técnico (WhatsFlux)")

    if "OK" in msg_retorno:
        colunas_tecnicos = st.columns(len(status_whats))
        for col, (tecnico, status) in zip(colunas_tecnicos, status_whats.items()):
            with col:
                badge = '<span style="color: #4ade80; font-weight: bold;">🟢 ONLINE</span>' if status == "online" else '<span style="color: #f87171; font-weight: bold;">🔴 OFFLINE</span>'
                st.markdown(f"""
                <div style="background-color: #1e293b; padding: 12px; border-radius: 8px; border: 1px solid #334155; text-align: center;">
                    <div style="font-weight: bold; margin-bottom: 8px; font-size: 15px; color: #f8fafc;">{tecnico}</div>
                    <div>{badge}</div>
                </div>
                """, unsafe_allow_html=True)
    else:
        st.error(f"Erro WhatsFlux: {msg_retorno}")

    # 4. KANBAN (TAREFAS PENDENTES)
    st.write("---")
    col_titulo, col_audio = st.columns([3, 1])

    with col_titulo:
        st.subheader("🔔 Fila de tarefa pendente - Kanban")

    with col_audio:
        renderizar_botao_audio()

    if st.session_state.get("play_alert", False):
        st.session_state.play_alert = False

    tarefas_exibidas = st.session_state.get("tarefas_kanban", {})

    if tarefas_exibidas:
        for t_id, info in list(tarefas_exibidas.items()):
            if st.session_state.editando_id == t_id:
                # =====================================================
                # MODO DE EDIÇÃO DA TAREFA
                # =====================================================
                col_input, col_salvar, col_canc = st.columns([0.76, 0.12, 0.12])
                with col_input:
                    novo_titulo = st.text_input(
                        f"Editar Tarefa #{t_id}",
                        value=info['titulo'],
                        key=f"input_inline_{t_id}",
                        label_visibility="collapsed"
                    )
                with col_salvar:
                    if st.button("💾 Salvar", key=f"btn_salvar_in_{t_id}", type="primary", use_container_width=True):
                        st.session_state.tarefas_kanban[t_id]["titulo"] = novo_titulo
                        salvar_tarefas(st.session_state.tarefas_kanban)
                        st.session_state.editando_id = None
                        st.rerun()
                with col_canc:
                    if st.button("❌ Cancelar", key=f"btn_canc_in_{t_id}", use_container_width=True):
                        st.session_state.editando_id = None
                        st.rerun()
            else:
                # =====================================================
                # MODO DE VISUALIZAÇÃO COM EDIÇÃO/EXCLUSÃO FUNCIONANDO
                # =====================================================
                col_card, col_edit, col_del = st.columns([0.90, 0.05, 0.05])

                with col_card:
                    st.markdown(f"""
                    <div class="kanban-box">
                        <div style="display: flex; align-items: center; overflow: hidden; white-space: nowrap; text-overflow: ellipsis;">
                            <span style="color:#fbbf24; font-size:18px; margin-right: 8px;">⚠️</span>
                            <span>
                                <strong>Tarefa #{t_id}</strong> &nbsp;Criada {info['data_criacao']} &nbsp;|&nbsp; 
                                <strong>Assunto:</strong> {info['titulo']} &nbsp;|&nbsp; 
                                <span style="color:#f59e0b; font-weight:bold;">Status: {info['status']}</span>
                            </span>
                        </div>
                    </div>
                    """, unsafe_allow_html=True)

                with col_edit:
                    if st.button("✏️", key=f"btn_edt_{t_id}", help="Editar Tarefa", use_container_width=True):
                        st.session_state.editando_id = t_id
                        st.rerun()

                with col_del:
                    if st.button("🗑️", key=f"btn_del_{t_id}", help="Excluir Tarefa", use_container_width=True):
                        del st.session_state.tarefas_kanban[t_id]
                        salvar_tarefas(st.session_state.tarefas_kanban)
                        st.rerun()

                st.markdown('<div style="margin-bottom: 4px;"></div>', unsafe_allow_html=True)
    else:
        st.info("Nenhuma tarefa pendente registrada no painel.")

    # 5. AGENTES DE PLANTÃO
    st.write("---")
    st.subheader("👨‍💻 Agentes de Plantão")
    df_agentes = pd.DataFrame(agentes, columns=["Nome", "Status"])
    st.dataframe(df_agentes, use_container_width=True)

render_painel_monitoramento()
