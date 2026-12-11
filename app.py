import os
import streamlit as st
from dotenv import load_dotenv
from src.agent import ask_tutor

load_dotenv(override=True)

# Vlastní VUT/FSI SVG ikona pro záložku prohlížeče (červený čtverec s bílým symbolem integrálu)
FSI_FAVICON = """
<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 64 64">
  <rect width="64" height="64" rx="14" fill="#E4002B"/>
  <text x="50%" y="54%" dominant-baseline="middle" text-anchor="middle"
        font-family="Georgia, serif" font-size="38" font-weight="bold" fill="#FFFFFF">∫</text>
</svg>
"""

st.set_page_config(
    page_title="FSI VUT | AI Tutor Matematiky",
    page_icon=FSI_FAVICON,
    layout="wide"
)

# Vlastní CSS pro čistší vzhled a skrytí vývojářského menu
st.markdown("""
<style>
    /* Skrytí tlačítka Deploy a horní barevné linky */
    .stDeployButton {display: none;}
    header[data-testid="stHeader"] {background: transparent;}
    
    /* VUT akcent u hlavního nadpisu */
    .vut-badge {
        background-color: #E4002B;
        color: white;
        padding: 3px 10px;
        border-radius: 6px;
        font-size: 0.85rem;
        font-weight: 700;
        vertical-align: middle;
        margin-right: 8px;
    }
    
    /* Zaoblení zpráv v chatu */
    [data-testid="stChatMessage"] {
        border-radius: 12px;
        padding: 12px 16px;
        margin-bottom: 8px;
    }
</style>
""", unsafe_allow_html=True)

# Načtení výchozího klíče (.env nebo Streamlit Secrets)
default_key = os.getenv("OPENAI_API_KEY", "")
if not default_key:
    try:
        default_key = st.secrets.get("OPENAI_API_KEY", "")
    except Exception:
        default_key = ""


def export_chat_markdown(messages: list) -> str:
    """Převede historii chatu do přehledného Markdown souboru ke stažení."""
    lines = ["# Zápis z konzultace – AI Tutor Matematiky (FSI VUT)\n"]
    for msg in messages:
        role_title = "👨‍🎓 Student" if msg["role"] == "user" else "🎓 AI Tutor FSI"
        lines.append(f"### {role_title}\n{msg.get('content', '')}\n")
        if msg.get("sources"):
            lines.append("**Použité podklady:** " + ", ".join(msg["sources"]) + "\n")
        lines.append("---\n")
    return "\n".join(lines)


with st.sidebar:
    st.markdown("### <span class='vut-badge'>FSI VUT</span> Nastavení", unsafe_allow_html=True)

    user_api_key = st.text_input(
        "🔑 OpenAI API klíč:",
        value=default_key,
        type="password",
        placeholder="sk-proj-...",
        help="Klíč se ukládá pouze do aktuální relace prohlížeče a nikam se neodesílá."
    )
    if not user_api_key:
        st.warning("Pro spuštění chatu vlož svůj OpenAI API klíč.")

    mode = st.radio(
        "Režim výuky:",
        ["Učitel", "Zkoušející"],
        help="Učitel vysvětluje teorii krok za krokem. Zkoušející zadává příklady a kontroluje tvůj postup."
    )
    
    topic = st.selectbox(
        "Okruh učiva:",
        [
            "Všechna témata",
            "Komplexní čísla a polynomy",
            "Lineární algebra (matice, vektory, soustavy)",
            "Posloupnosti a řady",
            "Limity a spojitost funkcí",
            "Diferenciální počet (derivace, průběh funkce)",
            "Integrální počet (neurčitý a určitý integrál)"
        ]
    )

    st.write("")
    has_history = "messages" in st.session_state and len(st.session_state.messages) > 1
    if has_history:
        col_s1, col_s2 = st.columns(2)
        with col_s1:
            if st.button("🗑️ Smazat chat", use_container_width=True):
                st.session_state.messages = [
                    {"role": "assistant", "content": "Historie vymazána. S jakým tématem nebo příkladem budeme pokračovat?", "sources": []}
                ]
                st.session_state.active_image = None
                st.rerun()
        with col_s2:
            st.download_button(
                label="💾 Uložit zápis",
                data=export_chat_markdown(st.session_state.messages),
                file_name="zapis_matematika_fsi.md",
                mime="text/markdown",
                use_container_width=True
            )
    else:
        if st.button("🗑️ Smazat chat", use_container_width=True):
            st.session_state.messages = [
                {"role": "assistant", "content": "Historie vymazána. S jakým tématem nebo příkladem budeme pokračovat?", "sources": []}
            ]
            st.session_state.active_image = None
            st.rerun()

# Hlavička aplikace
st.markdown("## <span class='vut-badge'>FSI VUT</span> AI Tutor Matematiky", unsafe_allow_html=True)
st.caption(f"Režim: **{mode}**  |  Okruh: **{topic}**  |  Podklady: Přednášky a cvičení FSI")

if "messages" not in st.session_state:
    st.session_state.messages = [
        {
            "role": "assistant",
            "content": "Ahoj! Jsem tvůj AI tutor pro matematiku na FSI VUT. Vyber si vlevo režim a okruh učiva, napiš dotaz, přilož fotku příkladu, nebo použij rychlá tlačítka níže.",
            "sources": []
        }
    ]

if "active_image" not in st.session_state:
    st.session_state.active_image = None
    st.session_state.active_mime = "image/png"

# Vykreslení historie chatu (vlastní avatary)
for message in st.session_state.messages:
    avatar_icon = "🧑‍🎓" if message["role"] == "user" else "📐"
    with st.chat_message(message["role"], avatar=avatar_icon):
        if message.get("image"):
            st.image(message["image"], width=360)
        if message["content"]:
            st.markdown(message["content"])
        if message.get("sources"):
            with st.expander("📚 Použité podklady ze skript FSI"):
                for src in message["sources"]:
                    st.write(f"- `{src}`")

# Rychlá akční tlačítka (jen pokud je zadán API klíč)
quick_prompt = None
if user_api_key.strip():
    st.write("")
    q_col1, q_col2, q_col3 = st.columns(3)
    with q_col1:
        if st.button("🎲 Zadat příklad k procvičení", use_container_width=True):
            quick_prompt = f"Zadej mi jeden typický zkouškový příklad z okruhu: {topic}."
    with q_col2:
        if st.button("💡 Potřebuji nápovědu", use_container_width=True):
            quick_prompt = "Zasekl jsem se. Dej mi prosím jen malou nápovědu k dalšímu kroku, bez prozrazení výsledku."
    with q_col3:
        if st.button("📝 Vysvětlit celý postup", use_container_width=True):
            quick_prompt = "Ukaž mi prosím kompletní vzorové řešení tohoto příkladu krok za krokem."

# Vstupní pole chatu
prompt_data = st.chat_input(
    "Napiš dotaz, svůj postup řešení, nebo přilož fotku příkladu...",
    accept_file=True,
    file_type=["png", "jpg", "jpeg", "webp"],
    disabled=not bool(user_api_key.strip())
)

# Zpracování vstupu (buď z textového pole, nebo z rychlého tlačítka)
if prompt_data or quick_prompt:
    if prompt_data:
        user_text = prompt_data.text
        uploaded_files = prompt_data.files
    else:
        user_text = quick_prompt
        uploaded_files = []

    new_img_bytes = None
    if uploaded_files:
        new_img_bytes = uploaded_files[0].getvalue()
        st.session_state.active_image = new_img_bytes
        st.session_state.active_mime = uploaded_files[0].type or "image/png"

    st.session_state.messages.append({
        "role": "user",
        "content": user_text,
        "image": new_img_bytes
    })
    with st.chat_message("user", avatar="🧑‍🎓"):
        if new_img_bytes:
            st.image(new_img_bytes, width=360)
        if user_text:
            st.markdown(user_text)

    with st.chat_message("assistant", avatar="📐"):
        with st.spinner("Analyzuji zadání, hledám ve skriptech a ověřuji výpočty..."):
            reply, used_sources = ask_tutor(
                user_message=user_text,
                chat_history=st.session_state.messages[:-1],
                mode=mode,
                topic=topic,
                image_bytes=st.session_state.active_image,
                image_mime=st.session_state.active_mime,
                api_key=user_api_key
            )
            st.markdown(reply)
            if used_sources:
                with st.expander("📚 Použité podklady ze skript FSI"):
                    for src in used_sources:
                        st.write(f"- `{src}`")
            st.session_state.messages.append({
                "role": "assistant",
                "content": reply,
                "sources": used_sources
            })
            st.rerun()