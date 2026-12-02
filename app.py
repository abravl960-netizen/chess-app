
import streamlit as st
import socket
from supabase import create_client, Client

PARTICIPANTS = [
    "Сергей", "Асельжан", "Тимур", "Карина", "Дана", "Алексей",
    "Дарина", "Артур", "Саят", "Зияда", "Ансар", "Жансая"
]

st.set_page_config(
    page_title="Тайный Санта",
    page_icon="🎅",
    layout="centered"
)

st.markdown("""
<style>
.main { max-width: 720px; }
.stButton button {
    width: 100%;
    border-radius: 12px;
    min-height: 42px;
}
.santa-title {
    text-align: center;
    font-size: 2.2rem;
    font-weight: 800;
}
.santa-subtitle {
    text-align: center;
    color: #888;
    margin-bottom: 1.5rem;
}
</style>
""", unsafe_allow_html=True)

st.markdown(
    '<div class="santa-title">🎅 Тайный Санта</div>',
    unsafe_allow_html=True
)
st.markdown(
    '<div class="santa-subtitle">Выбери своё имя и узнай, кому готовить подарок</div>',
    unsafe_allow_html=True
)

# 1. Проверяем настройки
try:
    url = st.secrets["supabase"]["url"].strip()
    key = st.secrets["supabase"]["service_role_key"].strip()
except Exception as e:
    st.error("Ошибка настроек Streamlit Secrets")
    st.code(str(e))
    st.stop()

# 2. Проверяем DNS
st.info("Проверяем подключение к Supabase...")

try:
    hostname = url.replace("https://", "").replace("http://", "").split("/")[0]
    ip = socket.gethostbyname(hostname)
    st.success(f"DNS работает. IP сервера: {ip}")
except Exception as e:
    st.error("Не удалось найти сервер Supabase через DNS.")
    st.code(str(e))
    st.stop()

# 3. Подключаемся к базе
try:
    @st.cache_resource
    def get_supabase():
        return create_client(url, key)

    supabase = get_supabase()
    st.success("Соединение с Supabase создано!")

except Exception as e:
    st.error("Ошибка создания подключения")
    st.code(str(e))
    st.stop()

# 4. Создаём жеребьёвку и получаем результаты
try:
    supabase.rpc("ensure_santa_draw").execute()

    response = (
        supabase.table("santa_assignments")
        .select("giver, recipient")
        .execute()
    )

    assignments = {
        row["giver"]: row["recipient"]
        for row in response.data
    }

except Exception as e:
    st.error("Ошибка SQL или обращения к Supabase")
    st.code(str(e))
    st.stop()

# 5. Проверяем результаты
if len(assignments) != len(PARTICIPANTS):
    st.error(
        f"Неправильное количество участников: "
        f"{len(assignments)} вместо {len(PARTICIPANTS)}"
    )
    st.stop()

# 6. Интерфейс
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
    recipient = assignments.get(name)

    if recipient is None:
        st.error("Для этого участника нет результата жеребьёвки.")
        st.stop()

    st.success(f"Привет, {name}! 🎄")
    st.markdown("### Тебе нужно подарить подарок:")

    st.markdown(
        f"""
        <div style="
            padding:24px;
            border-radius:16px;
            background:rgba(128,128,128,.12);
            text-align:center;
            font-size:2rem;
            font-weight:800;
        ">🎁 {recipient}</div>
        """,
        unsafe_allow_html=True
    )

    st.info("Запомни своего получателя и не раскрывай секрет!")

    if st.button("Назад к списку участников"):
        st.session_state.selected_name = None
        st.rerun()

st.divider()
st.caption(
    "Тайный Санта • Результаты сохраняются "
    "и не меняются при повторном входе."
)
