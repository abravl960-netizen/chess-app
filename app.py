import json
import streamlit as st
import streamlit.components.v1 as components
from supabase import create_client, Client

st.set_page_config(page_title="Шахматы Онлайн", page_icon="♟️", layout="centered")

url = st.secrets["SUPABASE_URL"]
key = st.secrets["SUPABASE_KEY"]

def get_supabase() -> Client:
    client = create_client(url, key)
    if "access_token" in st.session_state and "refresh_token" in st.session_state:
        try:
            client.auth.set_session(
                st.session_state["access_token"],
                st.session_state["refresh_token"]
            )
        except Exception:
            st.session_state.clear()
    return client

supabase = get_supabase()

# --- БЛОК АВТОРИЗАЦИИ ---
if "user" not in st.session_state:
    st.title("♟️ Шахматы с ИИ-анализатором")
    st.write("Войдите в свой аккаунт или зарегистрируйтесь, чтобы сохранять партии.")

    tab_login, tab_signup = st.tabs(["Вход", "Регистрация"])

    with tab_login:
        with st.form("login_form"):
            email = st.text_input("Email")
            password = st.text_input("Пароль", type="password")
            submitted = st.form_submit_button("Войти", use_container_width=True)
            if submitted:
                try:
                    res = supabase.auth.sign_in_with_password({
                        "email": email,
                        "password": password
                    })
                    st.session_state["user"] = res.user
                    st.session_state["access_token"] = res.session.access_token
                    st.session_state["refresh_token"] = res.session.refresh_token
                    st.rerun()
                except Exception:
                    st.error("Неверный email или пароль.")

    with tab_signup:
        with st.form("signup_form"):
            new_email = st.text_input("Email")
            new_password = st.text_input("Придумайте пароль (минимум 6 символов)", type="password")
            reg_submitted = st.form_submit_button("Создать аккаунт", use_container_width=True)
            if reg_submitted:
                try:
                    res = supabase.auth.sign_up({
                        "email": new_email,
                        "password": new_password
                    })
                    if res.session:
                        st.session_state["user"] = res.user
                        st.session_state["access_token"] = res.session.access_token
                        st.session_state["refresh_token"] = res.session.refresh_token
                        st.rerun()
                    else:
                        st.success("Аккаунт создан! Теперь перейдите на вкладку «Вход».")
                except Exception as e:
                    st.error(f"Ошибка регистрации: {e}")

    st.stop()

# --- ЛИЧНЫЙ КАБИНЕТ И ИГРА ---
user = st.session_state["user"]

col1, col2 = st.columns([3, 1])
with col1:
    st.caption(f"👤 Игрок: **{user.email}**")
with col2:
    if st.button("Выйти", use_container_width=True):
        try:
            supabase.auth.sign_out()
        except Exception:
            pass
        st.session_state.clear()
        st.rerun()

if "save_game" in st.query_params:
    try:
        game_data = json.loads(st.query_params["save_game"])
        game_data["user_id"] = user.id
        supabase.table("games").insert(game_data).execute()
        st.toast("Партия сохранена в ваш профиль!", icon="✅")
    except Exception as e:
        st.error(f"Ошибка сохранения: {e}")
    st.query_params.clear()

with open("chess.html", "r", encoding="utf-8") as f:
    html_code = f.read()

# Передаём браузерной части только публичный Supabase key и JWT
# текущего вошедшего пользователя. Secret/service_role сюда не помещать.
online_config = {
    "supabaseUrl": url,
    "supabaseKey": key,
    "userId": str(user.id),
    "accessToken": st.session_state.get("access_token", ""),
    "refreshToken": st.session_state.get("refresh_token", ""),
}
config_script = (
    "<script>window.CHESS_ONLINE_CONFIG = "
    + json.dumps(online_config).replace("</", "<\\/")
    + ";</script>\n"
)
html_code = html_code.replace("</head>", config_script + "</head>", 1)

components.html(html_code, height=1120, scrolling=True)

st.divider()
st.subheader("📜 Мои сохранённые партии")

try:
    res = supabase.table("games").select("*").order("created_at", desc=True).limit(20).execute()
    if res.data:
        for row in res.data:
            date_str = row["created_at"][:10]
            with st.expander(f"[{date_str}] {row['opening']} — {row['result']}"):
                st.code(row["pgn"], language="text")
                if st.button("Удалить партию", key=f"del_{row['id']}"):
                    supabase.table("games").delete().eq("id", row["id"]).execute()
                    st.rerun()
    else:
        st.caption("У вас пока нет сохранённых партий. Сыграйте и нажмите «Сохранить партию в базу».")
except Exception:
    st.warning("Не удалось загрузить историю партий.")
