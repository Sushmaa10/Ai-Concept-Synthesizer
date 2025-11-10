import streamlit as st
import re
from workflow.concept_synthesizer import ConceptSynthesizerWorkflow
from utils.vector_db import get_vector_db
import config

st.set_page_config(
    page_title="AI Concept Synthesizer",
    layout="wide",
)

if "workflow" not in st.session_state:
    st.session_state.workflow = None

@st.cache_resource
def get_workflow():
    if st.session_state.workflow is None:
        st.session_state.workflow = ConceptSynthesizerWorkflow()
    return st.session_state.workflow

def main():
    st.markdown(
        """
        <h1 style="text-align:center;">AI Concept Synthesizer</h1>
        <p style="text-align:center; color:gray; font-size:18px;">
        Generate innovative hybrid AI concepts by combining ideas across domains.
        </p>
        """,
        unsafe_allow_html=True,
    )

    col_center = st.columns([1, 2, 1])[1]

    with col_center:
        st.markdown(
            "<h3 style='text-align:center;'>Query</h3>",
            unsafe_allow_html=True,
        )

        query = st.text_area(
            "Enter your problem or query:",
            height=150
        )

        generate_button = st.button("Generate Concepts", type="primary", use_container_width=True)

    st.markdown("<br>", unsafe_allow_html=True)

    if generate_button and query.strip():
        run_synthesizer(query.strip())
    elif generate_button:
        st.warning("Please enter a query first.")

def run_synthesizer(query: str):
    try:
        st.info("Processing your query. Please wait...")
        workflow = get_workflow()
        progress_bar = st.progress(0)
        status_text = st.empty()

        def update_progress(step, progress, message):
            progress_bar.progress(progress / 100)
            status_text.text(f"{message}")

        with st.spinner("Generating hybrid concepts..."):
            result = workflow.process_query(query, progress_callback=update_progress)

        progress_bar.empty()
        status_text.empty()

        if not result:
            st.error("No response from workflow. Please try again.")
            return

        error_message = result.get("error", None)
        if error_message:
            st.error(f"{error_message}")
            return

        display_results(result)

    except Exception as e:
        st.error(f"Exception occurred: {str(e)}")
        st.exception(e)

def display_results(result: dict):
    st.markdown("<hr>", unsafe_allow_html=True)
    st.markdown("<h2 style='text-align:center;'>Synthesized Results</h2>", unsafe_allow_html=True)
    st.markdown("<br>", unsafe_allow_html=True)

    concepts_data = result.get("concepts", {}).get("concepts", [])
    if not concepts_data:
        st.warning("No concepts generated. Try a different or broader query.")
        return

    st.success(f"Generated {len(concepts_data)} hybrid concept(s):")
    st.markdown("<br>", unsafe_allow_html=True)

    for i, concept in enumerate(concepts_data, 1):
        name = concept.get("name", f"Concept {i}")
        desc = clean_description(concept.get("description", ""))
        novelty = concept.get("novelty_score", 5)
        feasibility = concept.get("feasibility_score", 5)
        domains = ", ".join(concept.get("cited_domains", []))

        with st.container():
            st.markdown(f"### {i}. {name}")
            st.write(desc)
            st.write(f"**Novelty:** {novelty}/10 | **Feasibility:** {feasibility}/10")
            if domains:
                st.write(f"**Domains:** {domains}")
            st.markdown("<hr>", unsafe_allow_html=True)

def clean_description(desc: str) -> str:
    desc = re.sub(r"\*{2,}|-{3,}|={3,}", "", desc)
    desc = re.sub(r"\s+", " ", desc).strip()
    if not desc.endswith(('.', '!', '?')):
        desc += "."
    return desc

if __name__ == "__main__":
    main()
