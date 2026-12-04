
import streamlit as st
from supabase import create_client, Client

st.set_page_config(
    page_title="Тайный Санта 🎅",
    page_icon="🎅",
    layout="centered"
)

st.title("🎅 Тайный Санта")
st.write("Войди по своему имени и паролю, чтобы узнать, кому ты даришь подарок.")

@st.cache_resource
def get_supabase() -> Client:
    url = st.secrets["supabase"]["url"].rstrip("/")
    key = st.secrets["supabase"]["service_role_key"]
    return create_client(url, key)


def get_recipient(name):
    supabase = get_supabase()
    result = (
        supabase.table("santa_assignments")
        .select("recipient")
        .eq("giver", name)
        .limit(1)
        .execute()
    )

    if result.data:
        return result.data[0]["recipient"]

    return None


if "logged_in_user" not in st.session_state:
    st.session_state.logged_in_user = None


if st.session_state.logged_in_user is None:
    names = [
        "Сергей",
        "Асельжан",
        "Тимур",
        "Карина",
        "Дана",
        "Алексей",
        "Дарина",
        "Артур",
        "Саят",
        "Зияда",
        "Асанали",
        "Жансая"
    ]

    with st.form("login_form"):
        name = st.selectbox("Выбери своё имя", names)
        password = st.text_input("Введи пароль", type="password")
        submitted = st.form_submit_button("Войти", use_container_width=True)

    if submitted:
        try:
            correct_password = st.secrets["passwords"].get(name)

            if password == correct_password and correct_password:
                st.session_state.logged_in_user = name
                st.rerun()
            else:
                st.error("Неправильное имя или пароль!")

        except Exception:
            st.error("Ошибка настроек паролей в Streamlit Secrets.")

else:
    name = st.session_state.logged_in_user

    st.success(f"Привет, {name}! 🎄")

    try:
        recipient = get_recipient(name)

        if recipient:
            st.subheader("🎁 Ты даришь подарок:")
            st.title(recipient)
            st.balloons()
        else:
            st.error("Для тебя пока нет назначения. Проверь жеребьёвку.")

    except Exception as e:
        st.error("Не удалось подключиться к базе данных.")
        st.code(str(e))

    if st.button("Выйти из аккаунта"):
        st.session_state.logged_in_user = None
        st.rerun()
