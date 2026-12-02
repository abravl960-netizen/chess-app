import streamlit as st
from supabase import create_client, Client

PARTICIPANTS = [
    "Сергей", "Асельжан", "Тимур", "Карина", "Дана", "Алексей",
    "Дарина", "Артур", "Саят", "Зияда", "Ансар", "Жансая"
]

st.set_page_config(page_title="Тайный Санта", page_icon="🎅", layout="centered")

@st.cache_resource
def get_supabase() -> Client:
    url = st.secrets["supabase"]["url"]
    key = st.secrets["supabase"]["service_role_key"]
    return create_client(url, key)

st.markdown("""
<style>
    .main { max-width: 720px; }
    .stButton button { width: 100%; border-radius: 12px; min-height: 42px; }
    .santa-title { text-align:center; font-size:2.2rem; font-weight:800; }
    .santa-subtitle { text-align:center; color: #888; margin-bottom: 1.5rem; }
</style>
""", unsafe_allow_html=True)

st.markdown('<div class="santa-title">🎅 Тайный Санта</div>', unsafe_allow_html=True)
st.markdown('<div class="santa-subtitle">Выбери своё имя и узнай, кому готовить подарок</div>', unsafe_allow_html=True)

try:
    supabase = get_supabase()
    # Эта функция создаёт распределение только один раз.
    supabase.rpc("ensure_santa_draw").execute()
    response = supabase.table("santa_assignments").select("giver, recipient").execute()
    assignments = {row["giver"]: row["recipient"] for row in response.data}
except Exception as e:
    st.error("Не удалось подключиться к Supabase. Проверь настройки и SQL-инструкцию.")
    st.caption(f"Техническая ошибка: {e}")
    st.stop()

if len(assignments) != len(PARTICIPANTS):
    st.error("Распределение ещё не создано корректно. Проверь таблицу в Supabase.")
    st.stop()

if "selected_name" not in st.session_state:
    st.session_state.selected_name = None

if st.session_state.selected_name is None:
    st.write("### Кто ты?")
    for name in PARTICIPANTS:
        if st.button(f"Войти — {name}", key=f"enter_{name}"):
            st.session_state.selected_name = name
            st.rerun()
else:
    name = st.session_state.selected_name
    recipient = assignments[name]
    st.success(f"Привет, {name}! 🎄")
    st.markdown("### Тебе нужно подарить подарок:")
    st.markdown(
        f"""<div style="padding:24px; border-radius:16px; background:rgba(128,128,128,.12);
        text-align:center; font-size:2rem; font-weight:800;">🎁 {recipient}</div>""",
        unsafe_allow_html=True
    )
    st.info("Запомни своего получателя и не раскрывай секрет!")
    if st.button("Назад к списку участников"):
        st.session_state.selected_name = None
        st.rerun()

st.divider()
st.caption("Тайный Санта • Результаты сохраняются и не меняются при повторном входе.")
