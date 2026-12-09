import hashlib
import html
import logging
import re

import streamlit as st

from src.config.settings import Settings
from src.rag.pipeline import RAGPipeline


logger = logging.getLogger(__name__)

st.set_page_config(
    page_title="DocuMind AI | Ask your documents",
    page_icon="📄",
    layout="wide",
    initial_sidebar_state="collapsed",
)

for state_key, default_value in (
    ("rag_pipeline", None),
    ("document_info", None),
    ("document_fingerprint", None),
    ("chat_history", []),
):
    if state_key not in st.session_state:
        st.session_state[state_key] = (
            RAGPipeline() if state_key == "rag_pipeline" else default_value
        )

try:
    Settings.validate()
    configuration_error = None
except ValueError as error:
    configuration_error = str(error)

st.markdown(
    """
    <style>
    :root {
        color-scheme: light;
        --ink: #202124;
        --muted: #68707d;
        --line: #e7e8eb;
        --paper: #ffffff;
        --surface: #f8f8f9;
        --red: #e5322d;
        --red-dark: #c72622;
        --red-soft: #fff3f2;
        --green-soft: #eff8f2;
    }

    html, body, [class*="css"] {
        font-family: Inter, "Segoe UI", Arial, sans-serif;
    }
    .stApp { background: var(--paper); color: var(--ink); }
    header[data-testid="stHeader"] { background: transparent; }
    #MainMenu, footer { visibility: hidden; }
    .block-container {
        max-width: 1120px;
        padding: 0.6rem 1.5rem 4rem;
    }
    [id] { scroll-margin-top: 5rem; }

    .topbar {
        display: flex;
        align-items: center;
        justify-content: space-between;
        min-height: 68px;
        border-bottom: 1px solid var(--line);
    }
    .brand {
        color: var(--ink);
        font-size: 1.38rem;
        font-weight: 800;
        letter-spacing: -0.06em;
        text-decoration: none;
    }
    .stApp a.brand {
        color: var(--ink) !important;
        text-decoration: none !important;
    }
    .brand-mark { color: var(--red); }
    .nav-links { display: flex; align-items: center; gap: 1.8rem; }
    .nav-links a {
        color: #555b65;
        font-size: 0.87rem;
        font-weight: 600;
        text-decoration: none;
    }
    .nav-links a:hover { color: var(--red); }
    .nav-cta {
        padding: 0.63rem 1rem;
        border-radius: 0.55rem;
        background: var(--red);
        color: white !important;
    }

    .hero {
        padding: 4.1rem 0 2.4rem;
        text-align: center;
    }
    .eyebrow {
        display: inline-flex;
        align-items: center;
        gap: 0.45rem;
        padding: 0.4rem 0.75rem;
        border: 1px solid #f3d9d7;
        border-radius: 999px;
        background: var(--red-soft);
        color: var(--red-dark);
        font-size: 0.78rem;
        font-weight: 700;
    }
    .hero h1 {
        max-width: 780px;
        margin: 1.15rem auto 0.85rem;
        color: var(--ink);
        font-size: clamp(2.35rem, 5vw, 3.65rem);
        font-weight: 800;
        letter-spacing: -0.065em;
        line-height: 1.08;
    }
    .hero h1 span { color: var(--red); }
    .hero p {
        max-width: 620px;
        margin: 0 auto;
        color: var(--muted);
        font-size: 1.06rem;
        line-height: 1.7;
    }
    .section-heading {
        margin: 0 0 0.4rem;
        color: var(--ink);
        font-size: 1.35rem;
        font-weight: 750;
        letter-spacing: -0.035em;
    }
    .section-copy {
        margin: 0 0 1.2rem;
        color: var(--muted);
        font-size: 0.94rem;
    }
    [class*="st-key-upload_panel"] {
        padding: 1.4rem;
        border: 1px solid var(--line);
        border-radius: 1rem;
        background: #fff;
        box-shadow: 0 10px 32px rgba(27, 31, 39, 0.055);
    }
    [data-testid="stFileUploader"] {
        margin: 0.8rem 0 0.7rem;
    }
    [data-testid="stFileUploaderDropzone"] {
        box-sizing: border-box;
        min-height: 300px;
        padding: 2rem 1.25rem !important;
        display: flex;
        flex-direction: column;
        align-items: center;
        justify-content: center;
        gap: 0.8rem;
        border: 2px dashed #aa9bea !important;
        border-radius: 1.2rem !important;
        background: linear-gradient(145deg, #f5f3ff, #fbfaff) !important;
        transition: border-color 150ms ease, background 150ms ease,
            box-shadow 150ms ease;
    }
    [data-testid="stFileUploaderDropzone"]::before {
        content: "↑";
        order: 0;
        display: grid;
        width: 4.5rem;
        height: 4.5rem;
        place-items: center;
        border-radius: 50%;
        background: #e8e3fb;
        color: #6548c7;
        font-size: 2.8rem;
        font-weight: 600;
        line-height: 1;
    }
    [data-testid="stFileUploaderDropzone"]::after {
        content: "Upload your PDF";
        order: 1;
        color: var(--ink);
        font-size: 1.3rem;
        font-weight: 750;
        text-align: center;
    }
    [data-testid="stFileUploaderDropzone"] > span,
    [data-testid="stFileUploaderDropzone"] > button {
        order: 3;
    }
    [data-testid="stFileUploaderDropzone"]:hover {
        border-color: #765bd2 !important;
        background: linear-gradient(145deg, #f0edff, #f9f7ff) !important;
        box-shadow: 0 8px 22px rgba(101, 72, 199, 0.1);
    }
    [data-testid="stFileUploaderDropzoneInstructions"] {
        order: 2;
        display: flex;
        flex-direction: column;
        align-items: center;
        gap: 0.35rem;
        color: var(--muted);
        font-size: 1rem;
        text-align: center;
    }
    [data-testid="stFileUploaderDropzoneInstructions"]::before {
        content: "Drag and drop your PDF here";
        color: var(--muted);
        font-size: 1rem;
    }
    [data-testid="stFileUploaderDropzoneInstructions"] small {
        color: var(--muted);
        font-size: 0.88rem;
    }
    [data-testid="stFileUploaderDropzoneInstructions"] * {
        color: var(--muted) !important;
    }
    [data-testid="stFileUploaderDropzone"] button {
        order: 3;
        border: 1px solid #6548c7 !important;
        border-radius: 0.65rem !important;
        background: #6548c7 !important;
        color: white !important;
        font-weight: 650;
    }
    [data-testid="stFileUploaderDropzone"]:focus-within {
        outline: 3px solid rgba(101, 72, 199, 0.22);
        outline-offset: 3px;
    }
    [data-testid="stFileUploaderFile"] {
        border: 1px solid var(--line);
        border-radius: 0.65rem;
        background: white;
    }
    .stButton > button {
        min-height: 2.85rem;
        border: 1px solid var(--red);
        border-radius: 0.62rem;
        background: var(--red);
        color: white;
        font-size: 0.95rem;
        font-weight: 700;
        transition: background 150ms ease, transform 150ms ease;
    }
    .stButton > button:hover {
        border-color: var(--red-dark);
        background: var(--red-dark);
        color: white;
        transform: translateY(-1px);
    }
    .stButton > button:focus-visible {
        outline: 3px solid #f5b5b2;
        outline-offset: 2px;
    }
    .trust-row {
        display: flex;
        justify-content: center;
        flex-wrap: wrap;
        gap: 1.25rem;
        padding-top: 0.7rem;
        color: var(--muted);
        font-size: 0.8rem;
    }
    .document-card {
        padding: 1.15rem 1.25rem;
        border: 1px solid #dcebe1;
        border-radius: 0.85rem;
        background: var(--green-soft);
    }
    .document-name {
        overflow-wrap: anywhere;
        color: #214f35;
        font-size: 1rem;
        font-weight: 700;
    }
    .document-meta { color: #52705d; font-size: 0.85rem; }
    [class*="st-key-chat_panel"] {
        margin-top: 1.4rem;
        padding: 1.3rem;
        border: 1px solid #2f3136;
        border-radius: 1rem;
        background: #101214;
    }
    [class*="st-key-chat_panel"] .section-heading,
    [class*="st-key-chat_panel"] .section-copy,
    [data-testid="stChatInput"] *,
    [data-testid="stChatInput"] textarea,
    [data-testid="stChatInput"] .stChatInputTextArea,
    [data-testid="stChatInput"] .stChatInputTextArea textarea {
        color: white !important;
    }
    [data-testid="stChatMessage"] {
        border: 1px solid #475569;
        border-radius: 0.9rem;
        background: #334155;
        color: white;
    }
    [data-testid="stChatMessage"] > div,
    [data-testid="stChatMessage"] p,
    [data-testid="stChatMessage"] li,
    [data-testid="stChatMessage"] code,
    [data-testid="stChatMessage"] summary {
        color: white !important;
    }
    [data-testid="stChatMessage"] [data-testid="stChatMessageContent"] {
        background: transparent;
    }
    [data-testid="stChatInput"] {
        border-color: #dfe1e5;
        border-radius: 0.8rem;
        background: #1f1f1f;
    }
    [data-testid="stChatInput"] textarea::placeholder {
        color: rgba(255, 255, 255, 0.75) !important;
    }
    [data-testid="stChatInput"]:focus-within {
        border-color: var(--red);
        box-shadow: 0 0 0 2px #fce3e1;
    }
    [data-testid="stChatMessage"] details summary {
        color: var(--red-dark);
        font-weight: 650;
    }
    .feature-card {
        min-height: 150px;
        padding: 1.25rem;
        border: 1px solid var(--line);
        border-radius: 0.85rem;
        background: #fff;
    }
    .feature-icon {
        display: inline-flex;
        width: 2.4rem;
        height: 2.4rem;
        align-items: center;
        justify-content: center;
        margin-bottom: 0.85rem;
        border-radius: 0.7rem;
        background: var(--red-soft);
        font-size: 1.2rem;
    }
    .feature-card h3 {
        margin: 0 0 0.4rem;
        color: var(--ink);
        font-size: 1rem;
        font-weight: 700;
    }
    .feature-card p {
        margin: 0;
        color: var(--muted);
        font-size: 0.86rem;
        line-height: 1.55;
    }
    .footer {
        margin-top: 3.5rem;
        padding: 1.5rem 0 0;
        border-top: 1px solid var(--line);
        color: var(--muted);
        font-size: 0.82rem;
        text-align: center;
    }
    @media (max-width: 640px) {
        .block-container { padding: 0.3rem 1rem 3rem; }
        .topbar { min-height: 58px; }
        .nav-links { gap: 0.6rem; }
        .nav-links a:not(.nav-cta) { display: none; }
        .nav-cta { padding: 0.52rem 0.7rem; font-size: 0.78rem !important; }
        .hero { padding: 3rem 0 1.9rem; }
        .hero p { font-size: 0.96rem; }
        .upload-panel, .chat-shell { padding: 0.9rem; }
        .trust-row { flex-wrap: wrap; gap: 0.45rem 0.85rem; }
    }
    </style>
    """,
    unsafe_allow_html=True,
)
def _safe_error_message(error: Exception) -> str:
    message = str(error).strip() or "An unexpected error occurred."
    if Settings.GEMINI_API_KEY:
        message = message.replace(Settings.GEMINI_API_KEY, "[redacted]")
    message = re.sub(
        r"(?i)(api[_-]?key|key)=([^&\s]+)",
        r"\1=[redacted]",
        message,
    )
    return message


def _process_uploaded_pdf(uploaded_file) -> None:
    if uploaded_file is None:
        st.warning("Choose a PDF before starting document processing.")
        return

    content = uploaded_file.getvalue()
    fingerprint = hashlib.sha256(content).hexdigest()
    try:
        with st.spinner("Extracting text and creating your searchable index..."):
            result = st.session_state.rag_pipeline.process_document(
                pdf_bytes=content,
                filename=uploaded_file.name,
            )
    except Exception as error:
        logger.error("PDF processing failed (%s).", type(error).__name__)
        st.error(f"Could not process this PDF: {_safe_error_message(error)}")
        return

    st.session_state.document_info = result
    st.session_state.document_fingerprint = fingerprint
    st.session_state.chat_history = []
    st.success("Your document is ready. Ask a question below.")


def _render_sources(sources: list[dict]) -> None:
    if not sources:
        return

    with st.expander(f"Sources from your PDF ({len(sources)})"):
        for index, source in enumerate(sources, start=1):
            metadata = source.get("metadata", {})
            page_number = metadata.get("page_number", "N/A")
            score = source.get("score")
            st.markdown(f"**Source {index} · Page {page_number}**")
            if isinstance(score, (int, float)):
                st.caption(f"Similarity: {score:.3f}")
            st.write(metadata.get("text", ""))
            if index < len(sources):
                st.divider()


def _render_chat_history() -> None:
    for message in st.session_state.chat_history:
        with st.chat_message(message["role"]):
            st.markdown(message["content"])
            if message["role"] == "assistant":
                _render_sources(message.get("sources", []))


st.markdown(
    """
    <div class="topbar">
      <a class="brand" href="#" aria-label="DocuMind AI home">
        DocuMind<span class="brand-mark"> AI</span>
      </a>
      <nav class="nav-links" aria-label="Main navigation">
        <a href="#how-it-works">How it works</a>
        <a href="#features">Features</a>
        <a class="nav-cta" href="#upload">Chat with your PDF</a>
      </nav>
    </div>
    <section class="hero">
      <span class="eyebrow">✦ Your documents, understood</span>
      <h1>Answers are already<br><span>in your documents.</span></h1>
      <p>Upload a PDF and have a clear, grounded conversation with it.
      Every answer is connected to the pages it came from.</p>
    </section>
    """,
    unsafe_allow_html=True,
)

st.markdown('<div id="upload"></div>', unsafe_allow_html=True)
with st.container(border=True, key="upload_panel"):
    st.markdown(
        '<div class="section-heading">Start with a PDF</div>'
        '<p class="section-copy">Drop your document here or browse to select a file. '
        'Your document is processed for this session.</p>',
        unsafe_allow_html=True,
    )
    uploaded_file = st.file_uploader(
        "Choose a PDF document",
        type="pdf",
        max_upload_size=Settings.MAX_UPLOAD_SIZE_MB,
        help=f"PDF files up to {Settings.MAX_UPLOAD_SIZE_MB} MB.",
        key="pdf_upload",
        label_visibility="collapsed",
    ) # type: ignore
    process_clicked = st.button(
        "Process PDF",
        key="process_pdf",
        use_container_width=True,
        disabled=configuration_error is not None,
    )
    if configuration_error:
        st.error(f"Configuration issue: {configuration_error}")
    elif process_clicked:
        _process_uploaded_pdf(uploaded_file)

st.markdown(
    f"""
    <div class="trust-row">
      <span>PDF only</span><span>Up to {Settings.MAX_UPLOAD_SIZE_MB} MB</span>
      <span>Page-linked sources</span><span>Processed in this session</span>
    </div>
    """,
    unsafe_allow_html=True,

)
st.caption(
    "Extracted text is sent to the Gemini API to create embeddings and answer "
    "questions. Uploaded PDFs are not saved to disk by the application."
)

active_file_fingerprint = (
    hashlib.sha256(uploaded_file.getvalue()).hexdigest()
    if uploaded_file is not None
    else None
)
document_is_active = (
    st.session_state.get("document_info") is not None
    and active_file_fingerprint is not None
    and active_file_fingerprint
    == st.session_state.get("document_fingerprint")
)

if st.session_state.get("document_info") and not document_is_active:
    st.info("Process the selected PDF to start a new conversation with it.")

if document_is_active:
    info = st.session_state.document_info
    st.markdown('<div class="section-heading">Your document</div>',
                unsafe_allow_html=True)
    st.markdown(
        f"""
        <div class="document-card">
          <div class="document-name">✓ {html.escape(str(info["filename"]))}</div>
          <div class="document-meta">
            {info["total_pages"]} pages &nbsp;·&nbsp;
            {info["total_chunks"]} searchable sections
          </div>
        </div>
        """,
        unsafe_allow_html=True,
    )
    with st.container(border=True, key="chat_panel"):
        st.markdown(
            '<div class="section-heading">Ask your document</div>'
            '<p class="section-copy">Answers are based on the content of this PDF.</p>',
            unsafe_allow_html=True,
        )

        prompt = st.chat_input(
            "Ask a question about your PDF...",
            key="document_question",
            max_chars=2000,
        )
        if prompt:
            st.session_state.chat_history.append(
                {
                    "role": "user",
                    "content": prompt,
                }
            )
            try:
                with st.spinner("Searching the document..."):
                    response = st.session_state.rag_pipeline.ask_question(
                        question=prompt
                    )
                st.session_state.chat_history.append(
                    {
                        "role": "assistant",
                        "content": response["answer"],
                        "sources": response.get("sources", []),
                    }
                )
            except Exception as error:
                logger.error(
                    "Question answering failed (%s).", type(error).__name__
                )
                st.session_state.chat_history.append(
                    {
                        "role": "assistant",
                        "content": (
                            f"Unable to answer this question: "
                            f"{_safe_error_message(error)}"
                        ),
                        "sources": [],
                    }
                )

        _render_chat_history()
else:
    st.caption("Upload and process a PDF to open the document chat.")

st.markdown('<div id="how-it-works"></div>', unsafe_allow_html=True)
st.markdown(
    '<div class="section-heading">From PDF to an answer in three steps</div>',
    unsafe_allow_html=True,
)
steps = st.columns(3)
step_content = [
    ("01", "Upload", "Choose a searchable PDF from your device."),
    ("02", "Understand", "Text is extracted, split, and indexed for search."),
    ("03", "Ask", "Get a document-grounded answer with source pages."),
]
for column, (number, title, description) in zip(steps, step_content):
    with column:
        st.markdown(
            f"""
            <div class="feature-card">
              <span class="feature-icon">{number}</span>
              <h3>{title}</h3>
              <p>{description}</p>
            </div>
            """,
            unsafe_allow_html=True,
        )

st.markdown('<div id="features"></div>', unsafe_allow_html=True)
st.markdown(
    '<div class="section-heading">Built for better document reading</div>',
    unsafe_allow_html=True,
)
features = st.columns(3)
feature_content = [
    ("📑", "Page-level sources", "Trace answers back to the passages that support them."),
    ("🔎", "Semantic search", "Find relevant content by meaning, not only exact words."),
    ("🛡️", "Grounded responses", "The assistant can say when the PDF does not contain an answer."),
]
for column, (icon, title, description) in zip(features, feature_content):
    with column:
        st.markdown(
            f"""
            <div class="feature-card">
              <span class="feature-icon">{icon}</span>
              <h3>{title}</h3>
              <p>{description}</p>
            </div>
            """,
            unsafe_allow_html=True,
        )

st.markdown(
    '<div class="footer">DocuMind AI · Intelligent PDF question answering'
    ' · Built with Streamlit, Gemini, and FAISS</div>',
    unsafe_allow_html=True,
)
