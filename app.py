
import json
import importlib
import os
from io import StringIO

import streamlit as st

# Make sure the tool can be imported
MODULE_NAME = "Scenario_Competency_Tool"
if MODULE_NAME not in [m for m in list(globals()) + list(locals())]:
    # Ensure current working dir is on sys.path
    import sys
    here = os.path.dirname(os.path.abspath(__file__))
    if here not in sys.path:
        sys.path.append(here)

tool = importlib.import_module(MODULE_NAME)

st.set_page_config(page_title="Scenario & Competency Tool", page_icon="🎓", layout="wide")

st.title("🎓 Scenario & Competency Tool")
st.caption("Generate educator scenarios aligned to competencies, with role-play prompts and a rubric.")

with st.sidebar:
    st.header("Options")
    subject = st.text_input("Subject (optional)", value="")
    grade = st.text_input("Grade band (e.g., K-5, 6-8, 9-12)", value="")
    style = st.radio("Scenario style", options=["bullets", "paragraph"], index=0, horizontal=False)
    length = st.radio("Length", options=["short", "long"], index=0, horizontal=True)
    roleplay = st.checkbox("Generate role-play prompts", value=True)
    rubric_only = st.checkbox("Rubric only", value=False)
    seed = st.number_input("Random seed (optional)", value=0, step=1)
    if seed == 0:
        seed = None

    st.markdown("---")
    st.caption("Click **Generate** to produce scenarios and a rubric.")
    go = st.button("Generate")

def as_text_block(title: str, content: str) -> str:
    return f"# {title}\n\n{content}\n"

def run_generation():
    import random
    if seed is not None:
        random.seed(seed)

    # Build scenarios
    scenarios = {}
    outputs_text = []

    # Decide which generator to use
    def make_one(stage: str):
        # available functions in tool:
        #   - generate_scenario(stage, subject=None, grade=None, style="bullets", length="short")
        #   - expand_scenario(text, length="short", style="bullets")
        #   - expand_roleplay_scenario(text, length="short")
        base = tool.generate_scenario(stage=stage, subject=subject or None, grade=grade or None,
                                      style=style, length=length)
        if roleplay:
            expanded = tool.expand_roleplay_scenario(base, length=length)
        else:
            expanded = tool.expand_scenario(base, length=length, style=style)
        return base, expanded

    if not rubric_only:
        for stage in ["Current", "Gap", "Future"]:
            base, expanded = make_one(stage)
            scenarios[stage] = {
                "base": base,
                "expanded": expanded,
            }

    # Match competencies using concatenated text
    concat_text = ""
    if scenarios:
        for s in scenarios.values():
            concat_text += "\n" + s["base"] + "\n" + s["expanded"]
    matches = tool.match_competencies(concat_text)

    # Build rubric (assumes tool.generate_rubric(competencies, levels=None))
    # We'll pick up to 4 competencies (the tool's matcher already caps defaults).
    picked = []
    for m in matches:
        # entries look like '"Competency text here"'
        if isinstance(m, str):
            picked.append(m.strip('"'))
        if len(picked) >= 4:
            break
    if not picked:
        # fallback: take first 3 from global list if available
        try:
            picked = list(tool.competency_statements)[:3]
        except Exception:
            picked = ["Professional judgment", "Instructional planning", "Collaboration"]
    rubric = tool.generate_rubric(picked)

    # Assemble JSON for download
    payload = {
        "inputs": {
            "subject": subject or None,
            "grade": grade or None,
            "style": style,
            "length": length,
            "roleplay": roleplay,
            "seed": seed,
            "rubric_only": rubric_only,
        },
        "scenarios": scenarios,
        "competency_matches": matches,
        "rubric": rubric,
    }

    # Render UI
    if not rubric_only:
        st.subheader("Scenarios")
        cols = st.columns(3)
        for i, stage in enumerate(["Current", "Gap", "Future"]):
            with cols[i]:
                st.markdown(f"### {stage}")
                st.write(scenarios[stage]["base"])
                st.markdown("**Expanded**")
                st.write(scenarios[stage]["expanded"])

        st.markdown("### Suggested Competencies")
        if matches and isinstance(matches, list):
            for m in matches:
                st.write("- ", m)
        else:
            st.write(matches)

    st.markdown("### Rubric")
    st.code(rubric)

    # Downloads
    st.markdown("---")
    st.subheader("Export")
    json_str = json.dumps(payload, indent=2, ensure_ascii=False)
    st.download_button("Download JSON", data=json_str, file_name="scenario_competency_output.json", mime="application/json")

    # Plain text export
    txt_io = StringIO()
    if not rubric_only and scenarios:
        txt_io.write("SCENARIOS\n\n")
        for stage in ["Current", "Gap", "Future"]:
            txt_io.write(f"{stage}\n")
            txt_io.write(scenarios[stage]["base"] + "\n\n")
            txt_io.write("Expanded\n")
            txt_io.write(scenarios[stage]["expanded"] + "\n\n")
    txt_io.write("\nRUBRIC\n\n")
    txt_io.write(rubric + "\n")
    st.download_button("Download Text", data=txt_io.getvalue(), file_name="scenario_competency_output.txt", mime="text/plain")

if go:
    run_generation()
else:
    st.info("Set your options in the sidebar, then click **Generate**.")
