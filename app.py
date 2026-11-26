import base64
import os
import requests
import streamlit as st

# =========================================================
# 1. SETTINGS
# =========================================================
st.set_page_config(page_title="DocuMind AI", layout="centered")

BACKEND_URL = os.getenv("BACKEND_URL", "http://127.0.0.1:8000").rstrip("/")


# =========================================================
# 2. BACKEND API HELPERS
# =========================================================
def api_get(path):
    try:
        r = requests.get(f"{BACKEND_URL}{path}", timeout=15)
        r.raise_for_status()
        return r.json()
    except Exception:
        return []


def api_delete(path):
    try:
        requests.delete(f"{BACKEND_URL}{path}", timeout=15)
    except Exception:
        pass


def load_chat(chat_id):
    try:
        r = requests.get(f"{BACKEND_URL}/api/chats/{chat_id}", timeout=15)
        if r.status_code == 200:
            return r.json().get("messages", [])
    except Exception:
        pass
    return []


# =========================================================
# 3. SESSION STATE & CALLBACKS
# =========================================================
st.session_state.setdefault("chat_id", None)
st.session_state.setdefault("messages", [])


def new_chat():
    st.session_state.chat_id = None
    st.session_state.messages = []


def open_chat(chat_id):
    st.session_state.chat_id = chat_id
    st.session_state.messages = load_chat(chat_id)


def remove_chat(chat_id):
    api_delete(f"/api/chats/{chat_id}")
    if st.session_state.chat_id == chat_id:
        new_chat()


def remove_doc(doc_id):
    api_delete(f"/api/documents/{doc_id}")


# =========================================================
# 4. SIDEBAR
# =========================================================
with st.sidebar:
    st.subheader("DocuMind AI")
    st.button("+ New chat", use_container_width=True, on_click=new_chat)

    use_docs = st.toggle("Answer from my documents")

    with st.expander("My documents"):
        documents = api_get("/api/documents")
        if not documents:
            st.caption("None yet. Use the + in the chat box to add a PDF.")
        for d in documents:
            left, right = st.columns([0.8, 0.2])
            left.caption(d["filename"])
            right.button("✕", key=f"deldoc_{d['id']}",
                         on_click=remove_doc, args=(d["id"],))

    st.caption("Recent")
    for chat in api_get("/api/chats"):
        left, right = st.columns([0.8, 0.2])
        left.button(chat["title"], key=f"open_{chat['id']}",
                    use_container_width=True,
                    on_click=open_chat, args=(chat["id"],))
        right.button("✕", key=f"del_{chat['id']}",
                     on_click=remove_chat, args=(chat["id"],))


# =========================================================
# 5. DISPLAY & SEND MESSAGES
# =========================================================
def show_message(m):
    for url in m.get("images", []):
        st.image(base64.b64decode(url.split(",", 1)[1]), width=250)
    if m.get("files"):
        st.caption("📎 " + ", ".join(m["files"]))
    st.markdown(m["content"])
    if m.get("sources"):
        with st.expander(f"Sources ({len(m['sources'])})"):
            for s in m["sources"]:
                st.markdown(f"**[{s['n']}] {s['document']}, page {s['page']}**")
                st.caption(s["text"])


def answer(text, files, use_docs):
    images, file_names = [], []

    for f in files:
        if f.name.lower().endswith(".pdf"):
            try:
                res = requests.post(
                    f"{BACKEND_URL}/api/documents",
                    files={"file": (f.name, f.getvalue(), "application/pdf")},
                    timeout=30,
                )
                if res.status_code == 200:
                    file_names.append(f.name)
                    use_docs = True
                else:
                    st.warning(res.json().get("detail", "Could not upload PDF."))
            except Exception as exc:
                st.error(f"Upload failed: {exc}")
        else:
            data = base64.b64encode(f.getvalue()).decode()
            images.append(f"data:{f.type};base64,{data}")

    text = text or ("Describe this image." if images else "Summarize the uploaded document.")

    with st.spinner("Thinking..."):
        try:
            res = requests.post(
                f"{BACKEND_URL}/api/chat",
                json={
                    "chat_id": st.session_state.chat_id,
                    "text": text,
                    "use_docs": use_docs,
                    "images": images,
                    "file_names": file_names,
                },
                timeout=60,
            )
            if res.status_code != 200:
                st.error(res.json().get("detail", "Backend error."))
                return

            data = res.json()
            st.session_state.chat_id = data["chat_id"]
            st.session_state.messages = data["messages"]
            st.rerun()
        except Exception as exc:
            st.error(f"Could not connect to backend: {exc}")


# =========================================================
# 6. MAIN CHAT PAGE
# =========================================================
if not st.session_state.messages:
    st.markdown(
        "<h2 style='text-align:center;padding-top:6rem'>What can I help with?</h2>",
        unsafe_allow_html=True,
    )

for m in st.session_state.messages:
    with st.chat_message(m["role"]):
        show_message(m)

prompt = st.chat_input(
    "Message DocuMind AI",
    accept_file="multiple",
    file_type=["pdf", "png", "jpg", "jpeg"],
)
if prompt:
    answer(prompt.text, prompt.files, use_docs)