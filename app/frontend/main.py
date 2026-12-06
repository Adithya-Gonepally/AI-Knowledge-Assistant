
import streamlit as st
import requests

# --------------------------------
# CONFIGURATION
# --------------------------------

API_URL = "http://127.0.0.1:8000"

st.set_page_config(
    page_title="AI Knowledge Assistant",
    page_icon="📚",
    layout="wide"
)

st.title("📚 AI Knowledge Assistant")
st.caption("Your personal document question-answering assistant")


# --------------------------------
# SESSION STATE
# --------------------------------

if "token" not in st.session_state:
    st.session_state.token = None

if "user" not in st.session_state:
    st.session_state.user = None

if "active_conversation_id" not in st.session_state:
    st.session_state.active_conversation_id = None

if "source_cache" not in st.session_state:
    st.session_state.source_cache = {}


# --------------------------------
# AUTHENTICATION
# --------------------------------

if st.session_state.token is None:

    login_tab, register_tab = st.tabs(["Login", "Register"])

    with login_tab:
        st.subheader("Welcome back")

        with st.form("login_form"):
            email = st.text_input("Email")
            password = st.text_input("Password", type="password")

            login_clicked = st.form_submit_button(
                "Login",
                use_container_width=True
            )

        if login_clicked:
            try:
                response = requests.post(
                    f"{API_URL}/auth/login",
                    json={
                        "email": email,
                        "password": password
                    },
                    timeout=15
                )

                if response.status_code == 200:
                    data = response.json()
                    st.session_state.token = data["access_token"]

                    user_response = requests.get(
                        f"{API_URL}/auth/me",
                        headers={
                            "Authorization": f"Bearer {st.session_state.token}"
                        },
                        timeout=15
                    )

                    if user_response.status_code == 200:
                        st.session_state.user = user_response.json()
                        st.rerun()
                    else:
                        st.session_state.token = None
                        st.error("Could not retrieve user details.")

                else:
                    st.error(
                        response.json().get("detail", "Login failed")
                    )

            except requests.RequestException:
                st.error("Cannot connect to the backend.")

    with register_tab:
        st.subheader("Create your account")

        with st.form("register_form"):
            username = st.text_input("Username")
            register_email = st.text_input("Email")
            register_password = st.text_input(
                "Password",
                type="password"
            )

            register_clicked = st.form_submit_button(
                "Register",
                use_container_width=True
            )

        if register_clicked:
            try:
                response = requests.post(
                    f"{API_URL}/auth/register",
                    json={
                        "username": username,
                        "email": register_email,
                        "password": register_password
                    },
                    timeout=15
                )

                if response.status_code in (200, 201):
                    st.success(
                        "Registration successful! Please log in."
                    )
                else:
                    st.error(
                        response.json().get(
                            "detail",
                            "Registration failed"
                        )
                    )

            except requests.RequestException:
                st.error("Cannot connect to the backend.")


# --------------------------------
# AUTHENTICATED WORKSPACE
# --------------------------------

else:

    headers = {
        "Authorization": f"Bearer {st.session_state.token}"
    }

    st.success(
        f"Welcome, {st.session_state.user.get('username', 'User')}!"
    )

    # --------------------------------
    # DOCUMENT UPLOAD
    # --------------------------------

    st.divider()
    st.subheader("📤 Upload Documents")

    uploaded_file = st.file_uploader(
        "Choose a PDF file",
        type=["pdf"]
    )

    if st.button("Upload PDF", use_container_width=False):

        if uploaded_file is None:
            st.warning("Please select a PDF first.")

        else:
            try:
                with st.spinner("Uploading and processing document..."):

                    response = requests.post(
                        f"{API_URL}/documents/upload",
                        headers=headers,
                        files={
                            "file": (
                                uploaded_file.name,
                                uploaded_file.getvalue(),
                                "application/pdf"
                            )
                        },
                        timeout=180
                    )

                if response.status_code == 200:
                    st.success("Document uploaded successfully!")
                    st.rerun()
                else:
                    st.error(
                        response.json().get(
                            "detail",
                            "Upload failed"
                        )
                    )

            except requests.RequestException:
                st.error("Could not connect to backend.")

    # --------------------------------
    # DOCUMENT LIST
    # --------------------------------

    st.divider()
    st.subheader("📂 Your Documents")

    try:
        response = requests.get(
            f"{API_URL}/documents/",
            headers=headers,
            timeout=15
        )

        if response.status_code == 200:

            documents = response.json()["documents"]

            if not documents:
                st.info("No documents uploaded yet.")

            for document in documents:

                col1, col2 = st.columns([4, 1])

                with col1:
                    st.write(
                        f"📄 {document['filename']} "
                        f"(ID: {document['document_id']})"
                    )

                with col2:
                    if st.button(
                        "Delete",
                        key=f"delete_{document['document_id']}"
                    ):

                        delete_response = requests.delete(
                            f"{API_URL}/documents/{document['document_id']}",
                            headers=headers,
                            timeout=15
                        )

                        if delete_response.status_code == 200:
                            st.success("Document deleted.")
                            st.rerun()
                        else:
                            st.error("Deletion failed.")

        else:
            st.error("Could not load documents.")

    except requests.RequestException:
        st.error("Backend connection failed.")

    # --------------------------------
    # CONVERSATION MANAGEMENT
    # --------------------------------

    st.divider()
    st.header("💬 AI Knowledge Chat")
    st.caption("Ask questions about your uploaded documents.")

    try:
        conv_response = requests.get(
            f"{API_URL}/conversations/",
            headers=headers,
            timeout=15
        )

        if conv_response.status_code == 200:
            conversations = conv_response.json()
        else:
            conversations = []
            st.error("Could not load conversations.")

    except requests.RequestException:
        conversations = []
        st.error("Backend connection failed.")

    conversation_map = {
        item["id"]: item
        for item in conversations
    }

    # --------------------------------
    # CHAT SIDEBAR
    # --------------------------------

    with st.sidebar:

        st.title("📚 Knowledge Assistant")
        st.caption("Your personal AI workspace")

        st.divider()
        st.subheader("Conversations")

        with st.form("new_chat_form"):
            new_title = st.text_input(
                "Conversation title",
                value="New conversation"
            )

            create_chat = st.form_submit_button(
                "＋ New Chat",
                use_container_width=True
            )

        if create_chat:

            try:
                response = requests.post(
                    f"{API_URL}/conversations/",
                    headers=headers,
                    json={"title": new_title},
                    timeout=15
                )

                if response.status_code in (200, 201):
                    created = response.json()

                    st.session_state.active_conversation_id = created["id"]
                    st.rerun()

                else:
                    st.error("Could not create conversation.")

            except requests.RequestException:
                st.error("Backend connection failed.")

        if conversation_map:

            conversation_ids = list(conversation_map.keys())

            current_id = st.session_state.active_conversation_id

            if current_id not in conversation_ids:
                current_id = conversation_ids[0]

            selected_id = st.selectbox(
                "Chat history",
                options=conversation_ids,
                index=conversation_ids.index(current_id),
                format_func=lambda cid: conversation_map[cid]["title"]
            )

            st.session_state.active_conversation_id = selected_id

        st.divider()

        if st.button("Logout", use_container_width=True):
            st.session_state.token = None
            st.session_state.user = None
            st.session_state.active_conversation_id = None
            st.session_state.source_cache = {}
            st.rerun()

    # --------------------------------
    # CHAT INTERFACE
    # --------------------------------

    active_id = st.session_state.active_conversation_id

    if active_id is None:

        st.info(
            "Create a new conversation from the sidebar to start chatting."
        )

    else:

        # Load previous messages

        try:
            messages_response = requests.get(
                f"{API_URL}/conversations/{active_id}/messages",
                headers=headers,
                timeout=15
            )

            if messages_response.status_code == 200:

                messages = messages_response.json()

                for message in messages:

                    role = message["role"]

                    if role not in ("user", "assistant"):
                        continue

                    with st.chat_message(role):

                        st.markdown(message["content"])

                        if role == "assistant":

                            sources = st.session_state.source_cache.get(
                                message["content"],
                                []
                            )

                            if sources:

                                with st.expander(
                                    f"📑 Sources ({len(sources)})"
                                ):

                                    for source in sources:

                                        st.markdown(
                                            f"**📄 {source['filename']}**"
                                        )

                                        st.caption(
                                            f"Page: {source.get('page_number') or 'Unknown'}"
                                        )

                                        st.caption(
                                            source["content"][:300] + "..."
                                            if len(source["content"]) > 300
                                            else source["content"]
                                        )

            else:
                st.error("Could not load conversation messages.")

        except requests.RequestException:
            st.error("Could not connect to backend.")

        # --------------------------------
        # ASK QUESTION
        # --------------------------------

        question = st.chat_input(
            "Ask something about your documents..."
        )

        if question:

            with st.chat_message("user"):
                st.markdown(question)

            with st.chat_message("assistant"):

                with st.spinner("Searching documents and generating answer..."):

                    try:
                        response = requests.post(
                            f"{API_URL}/conversations/{active_id}/ask",
                            headers=headers,
                            json={"content": question},
                            timeout=120
                        )

                        if response.status_code == 200:

                            result = response.json()

                            answer = result["answer"]
                            sources = result.get("sources", [])

                            st.markdown(answer)

                            st.session_state.source_cache[answer] = sources

                            if sources:

                                with st.expander(
                                    f"📑 Sources ({len(sources)})"
                                ):

                                    for source in sources:

                                        st.markdown(
                                            f"**📄 {source['filename']}**"
                                        )

                                        st.caption(
                                            f"Page: {source.get('page_number') or 'Unknown'}"
                                        )

                                        st.caption(
                                            source["content"][:300] + "..."
                                            if len(source["content"]) > 300
                                            else source["content"]
                                        )

                            st.rerun()

                        else:
                            st.error(
                                response.json().get(
                                    "detail",
                                    "Could not generate an answer."
                                )
                            )

                    except requests.RequestException:
                        st.error("Could not connect to backend.")
