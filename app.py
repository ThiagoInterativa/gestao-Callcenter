import streamlit as st
import requests
from bs4 import BeautifulSoup
import pandas as pd
import time
from datetime import datetime
from zoneinfo import ZoneInfo
import unicodedata
import json
import os
import plotly.graph_objects as go

st.set_page_config(
    page_title="Gestor de ServiceDesk",
    page_icon="📡",
    layout="wide",
    initial_sidebar_state="expanded"
)

# ============================== # CONFIG # ==============================
LOGIN_URL = "https://pabx.evence.com.br/login"
MONITOR_URL = "https://pabx.evence.com.br/callcenter/monitoramentoAgentes/detalhes?agentes=46,47,49,50,52,53"
KANBAN_LOGIN_URL = "https://kanban.interativanet.com.br/?controller=AuthController&action=check"
KANBAN_URL = "https://kanban.interativanet.com.br/?controller=ProjectOverviewController&action=show&project_id=1&search=status%3Aopen"

EMAIL = st.secrets["EMAIL"]
SENHA = st.secrets["SENHA"]
KANBAN_USER = st.secrets["KANBAN_USER"]
KANBAN_PASS = st.secrets["KANBAN_PASS"]
TAREFAS_FILE = "tarefas_pendentes.json"

# ============================== # SIDEBAR PRO # ==============================
with st.sidebar:
    st.markdown("### 📡 NOC Control")
    refresh_rate = st.slider("Auto-refresh", 10, 300, 30, 5, help="Tempo em segundos para atualizar o painel")
    st.divider()
    st.markdown("**Status Integrações**")
    st.caption("PABX • Kanban • WhatsFlux")
    st.divider()
    st.markdown('<div style="font-size:12px; color:#64748b;">InterativaNET • ServiceDesk v2.0<br>Design System NOC</div>', unsafe_allow_html=True)

# ============================== # CSS PRO V2.0 # ==============================
st.markdown("""
<style>
@import url('https://fonts.googleapis.com/css2?family=Inter:wght@400;600;700&display=swap');
* { font-family: 'Inter', sans-serif; }

.stApp { background-color: #0A0E14; }

/* HEADER */
.noc-header {
    display:flex; justify-content:space-between; align-items:center;
    background: linear-gradient(135deg, #111827 0%, #1e293b 100%);
    border: 1px solid #1e293b;
    padding: 20px 28px; border-radius: 16px; margin-bottom: 24px;
}
.noc-header h1 { font-size: 28px; font-weight: 700; margin:0; letter-spacing: -0.5px; }
.noc-header p { color: #94a3b8; margin:4px 0 0 0; font-size: 14px; }

/* KPI CARDS */
.kpi-card {
    background: #151A23;
    border: 1px solid #1e293b;
    border-radius: 16px;
    padding: 20px;
    position: relative;
    overflow: hidden;
    transition: all 0.2s ease;
}
.kpi-card:hover { transform: translateY(-2px); border-color: #334155; }
.kpi-top { display:flex; justify-content:space-between; align-items:center; margin-bottom: 12px; }
.kpi-icon { width:40px; height:40px; border-radius: 10px; display:flex; align-items:center; justify-content:center; font-size:20px; }
.kpi-value { font-size: 32px; font-weight: 700; line-height:1; }
.kpi-label { font-size: 13px; color: #94a3b8; font-weight:600; text-transform:uppercase; letter-spacing:0.5px; margin-top:6px; }

.kpi-green { border-left: 4px solid #16a34a; }.kpi-green.kpi-icon { background: #16a34a1a; }
.kpi-red { border-left: 4px solid #dc2626; }.kpi-red.kpi-icon { background: #dc26261a; }
.kpi-yellow { border-left: 4px solid #eab308; }.kpi-yellow.kpi-icon { background: #eab3081a; }
.kpi-blue { border-left: 4px solid #3b82f6; }.kpi-blue.kpi-icon { background: #3b82f61a; }

/* DOT PULSE */
.dot { height:8px; width:8px; border-radius:50%; display:inline-block; margin-right:6px; }
.dot-green { background:#22c55e; box-shadow: 0 0 0 4px #22c55e30; animation: pulse 2s infinite; }
@keyframes pulse { 0% { box-shadow: 0 0 0 0 #22c55e50; } 70% { box-shadow: 0 0 0 8px #22c55e00; } 100% { box-shadow: 0 0 0 0 #22c55e00; } }

/* KANBAN MODERNO */
.task-card {
    background: #151A23;
    border: 1px solid #1e293b;
    border-radius: 12px;
    padding: 14px 18px;
    margin-bottom: 10px;
    display:flex; justify-content:space-between; align-items:center;
    transition: 0.2s;
}
.task-card:hover { border-color: #3b82f6; background: #1A2232; }
.task-id { background: #1e293b; padding: 4px 10px; border-radius: 20px; font-size: 12px; font-weight:700; color: #60a5fa; }
.task-status { font-size: 11px; font-weight:700; padding: 4px 10px; border-radius:20px; background:#f59e0b1a; color:#fbbf24; border:1px solid #f59e0b30; }

.tech-card {
    background: #151A23;
    border: 1px solid #1e293b;
    border-radius: 14px;
    padding: 16px;
    text-align:center;
}
.agent-badge {
    display:inline-flex; align-items:center; padding:6px 12px; border-radius:20px; font-size:13px; font-weight:600; margin:4px;
    border:1px solid;
}
</style>
""", unsafe_allow_html=True)

# ============================== # FUNÇÕES (MANTIDAS) # ==============================
def remover_acentos(txt): return ''.join(c for c in unicodedata.normalize('NFD', txt) if unicodedata.category(c)!= 'Mn')
def carregar_tarefas_salvas():
    if os.path.exists(TAREFAS_FILE):
        try:
            with open(TAREFAS_FILE, "r", encoding="utf-8") as f: return json.load(f)
        except: return {}
    return {}
def salvar_tarefas(tarefas):
    with open(TAREFAS_FILE, "w", encoding="utf-8") as f: json.dump(tarefas, f, indent=4, ensure_ascii=False)

def login():
    session = requests.Session()
    try:
        r = session.get(LOGIN_URL)
        soup = BeautifulSoup(r.text, "html.parser")
        token = soup.find("input", {"name": "_token"})["value"]
        payload = {"login": EMAIL, "senha": SENHA, "_token": token}
        res = session.post(LOGIN_URL, data=payload)
        return session if res.url!= LOGIN_URL else None
    except: return None

def login_kanban():
    session = requests.Session()
    try:
        r = session.get("https://kanban.interativanet.com.br/?controller=AuthController&action=login")
        soup = BeautifulSoup(r.text, "html.parser")
        csrf_token = soup.find("input", {"name": "csrf_token"})
        payload = {"username": KANBAN_USER, "password": KANBAN_PASS}
        if csrf_token: payload["csrf_token"] = csrf_token["value"]
        session.post(KANBAN_LOGIN_URL, data=payload)
        return session
    except: return None

def get_agentes(session):
    try:
        r = session.get(MONITOR_URL)
        soup = BeautifulSoup(r.text, "html.parser")
        tabela = soup.find("table")
        agentes = []
        if not tabela: return []
        for linha in tabela.find_all("tr"):
            cols = linha.find_all("td")
            if len(cols) >= 3:
                nome = cols[0].get_text(" ", strip=True).split("Última chamada")[0].strip()
                status_txt = remover_acentos(cols[2].get_text(strip=True).lower())
                if "pausa" in status_txt: status = "pausa"
                elif "ocupado" in status_txt or "falando" in status_txt: status = "ocupado"
                elif "livre" in status_txt: status = "livre"
                else: status = "offline"
                if nome: agentes.append((nome, status))
        return agentes
    except: return []

def login_e_get_status_whatsflux():
    login_api_url = "https://api.whatsflux.com.br/auth/login"
    users_api_url = "https://api.whatsflux.com.br/users"
    session = requests.Session()
    session.headers.update({"User-Agent": "Mozilla/5.0", "Accept": "application/json", "Content-Type": "application/json;charset=UTF-8", "Referer": "https://app.whatsflux.com.br/login", "Origin": "https://app.whatsflux.com.br"})
    tecnicos_alvo = ["Leonardo", "Matheus", "Gabriel", "Ramon", "Thiago", "Vinicius"]
    status_tecnicos = {nome: "offline" for nome in tecnicos_alvo}
    try:
        email_whats = st.secrets["WHATSFLUX_EMAIL"]
        senha_whats = st.secrets["WHATSFLUX_SENHA"]
    except KeyError: return "Configure Secrets", {}
    try:
        res_login = session.post(login_api_url, json={"email": email_whats, "password": senha_whats}, timeout=10)
        if res_login.status_code not in [200,201,302]: return f"Falha Auth {res_login.status_code}", {}
        token = res_login.json().get("token") or res_login.json().get("access_token")
        if token: session.headers.update({"Authorization": f"Bearer {token}"})
        res_users = session.get(users_api_url, timeout=10)
        if res_users.status_code!= 200: return f"Erro API {res_users.status_code}", {}
        dados_usuarios = res_users.json().get("users", [])
        def normalizar(t): return unicodedata.normalize('NFKD', t).encode('ASCII', 'ignore').decode('ASCII').lower().strip() if t else ""
        for usuario in dados_usuarios:
            nome_usuario = usuario.get("name", "")
            is_online = usuario.get("online", False)
            for tecnico in tecnicos_alvo:
                if normalizar(tecnico) in normalizar(nome_usuario) and is_online:
                    status_tecnicos[tecnico] = "online"
        return "OK", status_tecnicos
    except Exception as e: return f"Erro {str(e)[:20]}", {}

def atualizar_kanban(session_kb):
    if not session_kb: return
    try:
        r = session_kb.get(KANBAN_URL)
        soup = BeautifulSoup(r.text, "html.parser")
        atividades = soup.find_all("div", class_="activity-content")
        tarefas_atuais = st.session_state.tarefas_kanban.copy()
        houve_alteracao = False; disparar_som = False
        for atividade in reversed(atividades):
            title_p = atividade.find("p", class_="activity-title")
            if not title_p: continue
            texto_acao = title_p.get_text(" ", strip=True)
            link_task = title_p.find("a")
            date_span = title_p.find("small", class_="activity-date")
            if not link_task or not date_span: continue
            task_id = link_task.get_text(strip=True)
            data_atividade = date_span.get_text(strip=True)
            desc_div = atividade.find("div", class_="activity-description")
            titulo_tarefa = desc_div.find("p", class_="activity-task-title").get_text(strip=True) if desc_div else "Sem título"
            if "criou a tarefa" in texto_acao:
                if task_id not in tarefas_atuais:
                    tarefas_atuais[task_id] = {"titulo": titulo_tarefa, "data_criacao": data_atividade, "status": "Pendente"}
                    houve_alteracao = True; disparar_som = True
            elif "finalizou a tarefa" in texto_acao:
                if task_id in tarefas_atuais:
                    del tarefas_atuais[task_id]; houve_alteracao = True
        if houve_alteracao:
            st.session_state.tarefas_kanban = tarefas_atuais
            salvar_tarefas(tarefas_atuais)
            if disparar_som: st.session_state.play_alert = True
    except Exception as e: st.sidebar.error(f"Kanban: {e}")

# ============================== # STATE # ==============================
if "historico" not in st.session_state: st.session_state.historico = []
if "tarefas_kanban" not in st.session_state: st.session_state.tarefas_kanban = carregar_tarefas_salvas()
if "play_alert" not in st.session_state: st.session_state.play_alert = False
if "editando_id" not in st.session_state: st.session_state.editando_id = None
if "session" not in st.session_state or not st.session_state.session: st.session_state.session = login()
if "session_kanban" not in st.session_state or not st.session_state.session_kanban: st.session_state.session_kanban = login_kanban()

params = st.query_params
if "editar_tarefa" in params: st.session_state.editando_id = params["editar_tarefa"]; st.query_params.clear(); st.rerun()
if "deletar_tarefa" in params:
    tid = params["deletar_tarefa"]
    if tid in st.session_state.tarefas_kanban:
        del st.session_state.tarefas_kanban[tid]; salvar_tarefas(st.session_state.tarefas_kanban)
    st.query_params.clear(); st.rerun()

session = st.session_state.session
session_kb = st.session_state.session_kanban
if not session: st.error("Erro no login do PABX"); st.stop()

agentes = get_agentes(session)
atualizar_kanban(session_kb)

# ============================== # HEADER # ==============================
agora_br = datetime.now(ZoneInfo("America/Sao_Paulo"))
st.markdown(f"""
<div class="noc-header">
    <div>
        <h1>📡 Gestor de ServiceDesk</h1>
        <p>Intercom • Monitoramento em tempo real • {agora_br.strftime('%d/%m/%Y %H:%M:%S')}</p>
    </div>
    <div style="text-align:right;">
        <div style="font-size:12px; color:#64748b;">ATUALIZAÇÃO</div>
        <div style="font-weight:700;">A cada {refresh_rate}s <span class="dot dot-green"></span></div>
    </div>
</div>
""", unsafe_allow_html=True)

livres = sum(1 for _, s in agentes if s == "livre")
ocupados = sum(1 for _, s in agentes if s == "ocupado")
pausa = sum(1 for _, s in agentes if s == "pausa")
total = len(agentes)

st.session_state.historico.append({"time": agora_br, "livres": livres, "ocupados": ocupados, "pausa": pausa})
if len(st.session_state.historico) > 200: st.session_state.historico = st.session_state.historico[-200:]

# ============================== # KPIs # ==============================
c1, c2, c3, c4 = st.columns(4)
with c1: st.markdown(f'<div class="kpi-card kpi-green"><div class="kpi-top"><div class="kpi-icon">🟢</div><div style="color:#22c55e; font-size:12px;">● LIVE</div></div><div class="kpi-value">{livres}</div><div class="kpi-label">Agentes Livres</div></div>', unsafe_allow_html=True)
with c2: st.markdown(f'<div class="kpi-card kpi-red"><div class="kpi-top"><div class="kpi-icon">🔴</div><div style="color:#ef4444; font-size:12px;">OCUPADO</div></div><div class="kpi-value">{ocupados}</div><div class="kpi-label">Em Atendimento</div></div>', unsafe_allow_html=True)
with c3: st.markdown(f'<div class="kpi-card kpi-yellow"><div class="kpi-top"><div class="kpi-icon">🟡</div><div style="color:#eab308; font-size:12px;">PAUSA</div></div><div class="kpi-value">{pausa}</div><div class="kpi-label">Em Pausa</div></div>', unsafe_allow_html=True)
with c4: st.markdown(f'<div class="kpi-card kpi-blue"><div class="kpi-top"><div class="kpi-icon">👥</div><div style="color:#3b82f6; font-size:12px;">TOTAL</div></div><div class="kpi-value">{total}</div><div class="kpi-label">Plantão Atual</div></div>', unsafe_allow_html=True)

# ============================== # GRAFICO PLOTLY # ==============================
st.write("")
df_hist = pd.DataFrame(st.session_state.historico)
if not df_hist.empty:
    fig = go.Figure()
    fig.add_trace(go.Scatter(x=df_hist["time"], y=df_hist["livres"], name="Livres", line=dict(color="#22c55e", width=2.5), fill='tozeroy', fillcolor='rgba(34,197,94,0.1)'))
    fig.add_trace(go.Scatter(x=df_hist["time"], y=df_hist["ocupados"], name="Ocupados", line=dict(color="#ef4444", width=2.5), fill='tozeroy', fillcolor='rgba(239,68,68,0.08)'))
    fig.add_trace(go.Scatter(x=df_hist["time"], y=df_hist["pausa"], name="Pausa", line=dict(color="#eab308", width=2), mode='lines'))
    fig.update_layout(
        template="plotly_dark", paper_bgcolor='rgba(0,0,0,0)', plot_bgcolor='rgba(0,0,0,0)',
        height=280, margin=dict(l=0,r=0,t=10,b=0),
        legend=dict(orientation="h", y=1.1, x=0), yaxis=dict(gridcolor='#1e293b', dtick=1),
        xaxis=dict(gridcolor='#1e293b')
    )
    st.plotly_chart(fig, use_container_width=True, config={'displayModeBar': False})

# ============================== # WHATSFLUX + KANBAN LADO A LADO # ==============================
col_left, col_right = st.columns([1, 1.3])

with col_left:
    st.markdown("#### 👥 Suporte Técnico - WhatsFlux")
    msg_retorno, status_whats = login_e_get_status_whatsflux()
    if "OK" in msg_retorno:
        for tecnico, status in status_whats.items():
            online = status == "online"
            color = "#22c55e" if online else "#475569"
            bg = "#22c55e15" if online else "#1e293b"
            border = "#22c55e30" if online else "#1e293b"
            dot_class = "dot-green" if online else ""
            st.markdown(f"""
            <div style="background:{bg}; border:1px solid {border}; border-radius:12px; padding:12px 16px; margin-bottom:8px; display:flex; justify-content:space-between; align-items:center;">
                <div style="display:flex; align-items:center; gap:10px;">
                    <div style="width:32px; height:32px; border-radius:50%; background:#0f172a; display:flex; align-items:center; justify-content:center; font-weight:700; font-size:13px;">{tecnico[0]}</div>
                    <div><div style="font-weight:600; font-size:14px;">{tecnico}</div><div style="font-size:11px; color:#94a3b8;">Suporte N1</div></div>
                </div>
                <div style="font-size:12px; font-weight:700; color:{color};"><span class="dot {dot_class}" style="background:{color};"></span>{status.upper()}</div>
            </div>""", unsafe_allow_html=True)
    else: st.error(msg_retorno)

    st.markdown("#### 👨‍💻 Agentes de Plantão")
    for nome, status in agentes:
        cor = {"livre":"#22c55e", "ocupado":"#ef4444", "pausa":"#eab308", "offline":"#475569"}[status]
        st.markdown(f'<span class="agent-badge" style="background:{cor}15; border-color:{cor}40; color:{cor};">● {nome} • {status.upper()}</span>', unsafe_allow_html=True)

with col_right:
    # AUDIO
    def renderizar_botao_audio():
        audio_url = "https://notificationsounds.com/storage/sounds/file-sounds-1150-pristine.mp3"
        tocar = "true" if st.session_state.get("play_alert", False) else "false"
        st.components.v1.html(f"""
        <div style="display:flex; justify-content:flex-end;">
            <button id="btn-ativar-som" onclick="testarEAtivarSom()" style="background:#3b82f6; color:white; border:none; border-radius:10px; height:36px; font-weight:600; padding:0 16px; cursor:pointer;">🔊 Ativar Som</button>
        </div>
        <audio id="notif-sound" src="{audio_url}" preload="auto"></audio>
        <script>
        var audio=document.getElementById('notif-sound'); var deveTocar={tocar};
        function testarEAtivarSom(){{ audio.volume=1.0; audio.play().then(()=>alert("✅ Som ativado!")).catch(()=>alert("❌ Verifique o volume")); }}
        if(deveTocar&&audio){{ audio.volume=1.0; audio.play().catch(()=>{{}}); }}
        </script>""", height=45)

    c_tit, c_aud = st.columns([3,1])
    with c_tit: st.markdown("#### 🔔 Fila Kanban - Pendentes")
    with c_aud: renderizar_botao_audio()
    if st.session_state.get("play_alert", False): st.session_state.play_alert = False

    tarefas = st.session_state.get("tarefas_kanban", {})
    if not tarefas:
        st.success("✅ Nenhuma tarefa pendente. Tudo limpo!")
    else:
        for t_id, info in list(tarefas.items()):
            if st.session_state.editando_id == t_id:
                with st.container(border=True):
                    novo = st.text_input("Editar", value=info['titulo'], key=f"in_{t_id}", label_visibility="collapsed")
                    b1,b2 = st.columns(2)
                    if b1.button("💾 Salvar", key=f"sv_{t_id}", type="primary", use_container_width=True):
                        st.session_state.tarefas_kanban[t_id]["titulo"]=novo; salvar_tarefas(st.session_state.tarefas_kanban); st.session_state.editando_id=None; st.rerun()
                    if b2.button("Cancelar", key=f"cc_{t_id}", use_container_width=True): st.session_state.editando_id=None; st.rerun()
            else:
                st.markdown(f"""
                <div class="task-card">
                    <div style="display:flex; align-items:center; gap:12px; overflow:hidden;">
                        <span class="task-id">#{t_id}</span>
                        <div style="overflow:hidden; text-overflow:ellipsis; white-space:nowrap;">
                            <span style="font-weight:600;">{info['titulo']}</span>
                            <span style="color:#64748b; font-size:12px; margin-left:8px;">{info['data_criacao']}</span>
                        </div>
                    </div>
                    <span class="task-status">{info['status'].upper()}</span>
                </div>""", unsafe_allow_html=True)
                # Ações nativas
                ac1, ac2, _ = st.columns([0.1,0.1,0.8])
                if ac1.button("✏️", key=f"ed_{t_id}"): st.session_state.editando_id=t_id; st.rerun()
                if ac2.button("🗑️", key=f"dl_{t_id}"):
                    del st.session_state.tarefas_kanban[t_id]; salvar_tarefas(st.session_state.tarefas_kanban); st.rerun()

# AUTO REFRESH
time.sleep(refresh_rate)
st.rerun()
