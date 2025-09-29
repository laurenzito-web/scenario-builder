import argparse
import random
from textwrap import dedent

competency_statements = [
    "The learner describes ethical decision-making frameworks as applied to technology.",
    "The learner applies ethical concepts to emerging technology as it relates to society.",
    "The learner analyzes privacy ethics and identity as related to emerging technologies.",
    "The learner determines the credibility of research and data findings.",
    "The learner interprets data using statistical concepts and graphical depictions.",
    "The learner applies principles of probability to make decisions.",
    "The learner applies algebraic models and functions to real-world scenarios.",
    "The learner applies quantitative methods to make financial decisions.",
    "The learner applies geometric concepts and calculations to solve practical problems.",
    "The learner implements knowledge of their students' learning and developmental patterns in their instructional practices."
]

def generate_rubric(levels=None, competencies=None):
    """Generate a text rubric based on competency statements.

    levels: Optional list of ordered performance levels.
    Returns a formatted string.
    """
    default_levels = ["Not Competent", "Approaching Competency", "Competent"]
    levels = levels or default_levels

    def _describe_level_text(competency: str, level: str, levels_ref):
        comp_focus = competency.rstrip('.')
        if level == levels_ref[0]:
            return f"Does not demonstrate {comp_focus}; actions are missing, off-target, or counterproductive."
        if level == levels_ref[1]:
            return f"Demonstrates partial or inconsistent evidence of {comp_focus} in familiar contexts; needs guidance to sustain."
        return f"Demonstrates {comp_focus} consistently and appropriately in typical classroom contexts."

    lines = ["Rubric (Competency-Aligned):"]
    lines.append("")
    lines.append("Levels: " + " | ".join(levels))
    lines.append("")
    source_comps = competencies if competencies else competency_statements
    for comp in source_comps:
        lines.append(f"Criterion: {comp}")
        for lvl in levels:
            lines.append(f"- {lvl}: {_describe_level_text(comp, lvl, levels)}")
        lines.append("")
    return "\n".join(lines).strip()

def _rubric_lines_for_competency(competency: str, levels=None):
    levels = levels or ["Not Competent", "Approaching Competency", "Competent"]
    def _describe_level_text_local(competency_local: str, level_local: str) -> str:
        comp_focus_local = competency_local.rstrip('.')
        if level_local == levels[0]:
            return f"Does not demonstrate {comp_focus_local}; actions are missing, off-target, or counterproductive."
        if level_local == levels[1]:
            return f"Demonstrates partial or inconsistent evidence of {comp_focus_local} in familiar contexts; needs guidance to sustain."
        return f"Demonstrates {comp_focus_local} consistently and appropriately in typical classroom contexts."
    return [f"  - {lvl}: {_describe_level_text_local(competency, lvl)}" for lvl in levels]

def _select_rotating_emphasis(label: str, subject: str) -> str:
    """Select a rotating emphasis topic based on label and subject.

    Deterministic per (label, subject) within a run to vary across Current/Gap/Future and subjects.
    """
    topics = [
        "data-informed instruction",
        "differentiation",
        "equity and ethics",
        "academic vocabulary",
        "student discourse",
        "assessment for learning",
        "cross-curricular connection",
        "technology integration",
        "classroom routines",
        "social-emotional learning",
    ]
    key = f"{label}|{(subject or '').lower()}"
    idx = abs(hash(key)) % len(topics)
    return topics[idx]

def generate_scenario(label):
    if label == "Current":
        return "You assist a lead teacher in a K-5 classroom, focusing on basic instructional support."
    elif label == "Gap":
        return "You are expected to design learning activities but lack curriculum alignment experience."
    elif label == "Future":
        return "You independently plan cross-disciplinary lessons, using data to inform differentiated instruction."
    else:
        return "Unknown scenario."

def match_competencies(scenario_text, max_matches=4):
    matches = []
    for comp in competency_statements:
        if any(keyword in scenario_text.lower() for keyword in comp.lower().split()):
            matches.append(f'"{comp}"')
        if len(matches) == max_matches:
            break
    return matches if matches else ["Insufficient competency statements in competency file."]

def expand_scenario(label, subject=None, grade_band=None, emphasis=None, length="short", style="bullets"):
    base = generate_scenario(label)

    subject = subject or "ELA"
    grade_band = grade_band or "K-5"
    emphasis = emphasis or _select_rotating_emphasis(label, subject)

    bullets_short = [
        "Context: School setting, class composition, relevant schedules, and available resources.",
        "Task: The concrete instructional or planning task the educator must complete.",
        "Constraints: Time, materials, technology access, and policy considerations.",
        "Evidence: What student work/data will be collected and how it will be analyzed.",
        "Success Criteria: Observable outcomes and how they’ll be measured." ,
    ]

    bullets_long = bullets_short + [
        "Stakeholders: Roles of students, co-teachers, specialists, and families.",
        "Differentiation: Supports for varied readiness, language proficiency, and IEP/504 needs.",
        "Ethics & Equity: Privacy, bias, accessibility, and culturally responsive choices.",
        "Extension: Follow-up activities, cross-disciplinary links, or home connections.",
    ]

    bullets = bullets_short if length == "short" else bullets_long

    if style == "paragraph":
        # Compose a paragraph-style scenario using the same guidance concepts
        context_sentence = (
            "In a {grade_band} {subject} setting, you operate within a typical school schedule and resource environment, "
            "supporting instruction with the tools available while attending to classroom composition and routines."
        ).format(grade_band=grade_band, subject=subject)

        task_sentence = (
            "Your immediate task is to execute {emphasis} by planning and facilitating learning that builds on students' prior knowledge, "
            "aligns to standards, and makes reasoning visible through discussion and artifacts."
        ).format(emphasis=emphasis)

        constraints_sentence = (
            "Time is bounded by class periods and assessment windows; materials and technology availability vary, "
            "and school policies guide privacy, accommodations, and platform use."
        )

        evidence_sentence = (
            "You collect exit tickets, observation notes, and quick-check problems, then synthesize trends to adjust groups, "
            "reteach key concepts, and seed enrichment. Data is summarized in simple tables or charts to ground next steps."
        )

        differentiation_sentence = (
            "Instruction is differentiated through scaffolded prompts, language supports, and alternative representations, "
            "with targeted feedback for learners with IEP/504 plans and multilingual learners."
        )

        ethics_sentence = (
            "Throughout, you uphold equity and ethics by minimizing bias in tasks, protecting student privacy, and ensuring accessible materials, "
            "while fostering culturally responsive participation norms."
        )

        extension_sentence = (
            "Follow-up activities extend learning across disciplines and home connections, and reflections are used to refine pacing and strategy choice."
        )

        overview_line = f"Overview: {base}"

        narrative = "\n\n".join([
            overview_line,
            context_sentence,
            task_sentence,
            constraints_sentence,
            evidence_sentence,
            differentiation_sentence,
            ethics_sentence,
            extension_sentence,
        ])

        header_meta = f"Subject: {subject} | Grade Band: {grade_band}"
        if emphasis:
            header_meta += f" | Emphasis: {emphasis}"
        expanded = dedent(
            f"""
            Scenario Detail ({label}):
            {header_meta}

            {narrative}
            """
        ).strip()
    else:
        details = "\n".join(f"- {b}" for b in bullets)
        header_meta = f"Subject: {subject} | Grade Band: {grade_band}"
        if emphasis:
            header_meta += f" | Emphasis: {emphasis}"
        expanded = dedent(
            f"""
            Scenario Detail ({label}):
            {header_meta}

            Overview: {base}

            Guidance:
            {details}
            """
        ).strip()

    return expanded

def expand_roleplay_scenario(label, subject=None, grade_band=None, emphasis=None, length="short", style="paragraph"):
    base = generate_scenario(label)

    if subject is None:
        subject = random.choice(["ELA", "Math", "Science", "Social Studies"])  # diversify by default
    subject = subject
    grade_band = grade_band or "K-5"
    emphasis = emphasis or _select_rotating_emphasis(label, subject)

    header_meta = f"Subject: {subject} | Grade Band: {grade_band}"
    if emphasis:
        header_meta += f" | Emphasis: {emphasis}"
    header = dedent(
        f"""
        Role-Play Assessment ({label}):
        {header_meta}

        Overview: {base}
        """
    ).strip()

    if style == "paragraph":
        # Compose a concrete narrative situation without directives or advice
        subj = (subject or "ELA").lower()
        # Label-specific contextualizer (no directives)
        if label == "Current":
            label_context = "Within established routines, you are supporting instruction in a paraprofessional capacity (e.g., monitoring, prompting, circulating)."
        elif label == "Gap":
            label_context = "You are taking on select instructional moves beyond support duties while still relying on teacher plans and structures."
        elif label == "Future":
            label_context = "You are leading classroom instruction in the role of a K-5 educator, integrating data and cross-subject connections."
        else:
            label_context = "You are facilitating during a regular instructional period."
        if "ela" in subj:
            if label == "Current":
                para_lines = [
                    label_context,
                    "During a {grade_band} ELA read-aloud of a nonfiction passage about animals, the lead teacher is guiding the reading.".format(grade_band=grade_band),
                    "Earlier fluency checks indicated several students struggle to decode multisyllabic words.",
                    "As you circulate, a student pauses at the word \"hibernate,\" and nearby classmates look unsure; you notice the uncertainty cluster in one table group.",
                ]
            elif label == "Gap":
                para_lines = [
                    label_context,
                    "In a {grade_band} ELA lesson on a nonfiction passage about animals, the class reads a paragraph together.".format(grade_band=grade_band),
                    "Recent fluency data showed decoding challenges with multisyllabic words for a subset of students.",
                    "Midway through the read-aloud, a student hesitates on \"hibernate\" and others glance around; you have been asked to step in briefly during this portion of the lesson.",
                ]
            else:  # Future
                para_lines = [
                    label_context,
                    "You planned and are leading a {grade_band} ELA lesson using a nonfiction passage about animals.".format(grade_band=grade_band),
                    "Your review of fluency data noted multisyllabic decoding as a current need for several readers.",
                    "As the class reads chorally, a student pauses at \"hibernate\" and several peers show uncertainty; the moment aligns with the decoding focus and a recent science unit on animal adaptations.",
                ]
        elif "math" in subj:
            if label == "Current":
                para_lines = [
                    label_context,
                    "In a {grade_band} Math class, the teacher presents a word problem about sharing pizza to surface ideas about equivalent fractions.".format(grade_band=grade_band),
                    "Exit tickets last week showed some students match fractions only by equal numerators or denominators.",
                    "While monitoring partner talk, you hear a student pause comparing 3/6 and 1/2 as a few peers also look uncertain at the table.",
                ]
            elif label == "Gap":
                para_lines = [
                    label_context,
                    "During a {grade_band} Math lesson introducing equivalent fractions through a pizza-sharing context, students work through a model problem.".format(grade_band=grade_band),
                    "Recent checks showed confusion between simplifying and just matching numerators.",
                    "As the class discusses 3/6 and 1/2, a student hesitates to explain why they are equal; you have a short segment to facilitate this discussion turn.",
                ]
            else:
                para_lines = [
                    label_context,
                    "You designed and are leading a {grade_band} Math lesson launching equivalent fractions with a shared pizza scenario.".format(grade_band=grade_band),
                    "Your review of formative data highlighted common misconceptions about equivalence.",
                    "During a whole-class think-aloud on 3/6 and 1/2, a student pauses and several others track the confusion; the moment reflects the targeted concept and builds from a prior ratios activity.",
                ]
        elif "science" in subj:
            if label == "Current":
                para_lines = [
                    label_context,
                    "In a {grade_band} Science class, the teacher reviews steps for building simple circuits ahead of a short lab.".format(grade_band=grade_band),
                    "Notebook scans from last session showed uncertainty with key terms.",
                    "As you circulate during the read-through, a student lingers at the term \"resistance,\" and nearby students exchange unsure looks.",
                ]
            elif label == "Gap":
                para_lines = [
                    label_context,
                    "During a {grade_band} Science mini-lesson on simple circuits, the class reads the procedure together.".format(grade_band=grade_band),
                    "Recent notes flagged vocabulary as a sticking point for several groups.",
                    "Midway through, a student pauses at \"resistance\"; you have a brief portion of the lesson to guide this moment before the lab begins.",
                ]
            else:
                para_lines = [
                    label_context,
                    "You planned and are leading a {grade_band} Science lesson that revisits simple circuits to connect vocabulary with hands-on work.".format(grade_band=grade_band),
                    "Your review of notebooks highlighted terms that need consolidation.",
                    "As the class previews steps, a student hesitates at \"resistance\" and a few peers check the diagram; the timing aligns with the vocabulary focus before the lab.",
                ]
        elif "social" in subj or "history" in subj or "studies" in subj:
            if label == "Current":
                para_lines = [
                    label_context,
                    "In a {grade_band} Social Studies class, the teacher introduces a primary source excerpt about local community changes.".format(grade_band=grade_band),
                    "Reflections from last week showed several students blending fact and opinion when citing sources.",
                    "As you monitor reading groups, a student pauses at a line about a town vote and asks whether it counts as evidence.",
                ]
            elif label == "Gap":
                para_lines = [
                    label_context,
                    "During a {grade_band} Social Studies lesson, the class examines a primary source excerpt on community decisions.".format(grade_band=grade_band),
                    "Recent work samples showed difficulty distinguishing claims from supporting details.",
                    "Partway through a shared read, a student pauses at a sentence about a town vote; you have a short turn to guide the source-reading moment.",
                ]
            else:
                para_lines = [
                    label_context,
                    "You planned and are leading a {grade_band} Social Studies lesson using a primary source on local governance to connect claims and evidence.".format(grade_band=grade_band),
                    "A review of notebooks indicated students need more practice evaluating evidence in texts.",
                    "As the class reads, a student hesitates at a line about a town vote and several peers scan footnotes; the moment fits the day’s focus on sourcing.",
                ]
        else:
            para_lines = [
                label_context,
                "You are teaching a {grade_band} {subject} lesson that draws on recent class work.".format(grade_band=grade_band, subject=subject),
                "Recent classroom data indicated a recurring challenge with a foundational concept.",
                "In the middle of shared work, a student pauses on a key term or step, and several peers show uncertainty.",
                "The moment connects directly to that need and to a related concept from a recent lesson.",
            ]
        body = "\n\n".join(para_lines)
        return "\n\n".join([header, body])
    else:
        # Minimal, non-directive bullets
        situation = "Situation: {grade_band} {subject} class; moment connected to current learning.".format(
            grade_band=grade_band, subject=subject
        ) if not emphasis else "Situation: {grade_band} {subject} class; moment connected to {emphasis}.".format(
            grade_band=grade_band, subject=subject, emphasis=emphasis
        )
        bullets = [
            situation,
            "Question: What would you do as the Facilitator?",
        ]
        guidance = "\n".join(f"- {line}" for line in bullets)
        return "\n\n".join([header, guidance])

if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="Generate educator scenarios and match competencies.")
    parser.add_argument("--expanded", action="store_true", default=True, help="Show expanded scenarios with structured guidance.")
    parser.add_argument("--subject", type=str, default=None, help="Optional subject area (e.g., ELA, Math, Science).")
    parser.add_argument("--grade", type=str, default=None, help="Optional grade band (e.g., K-5, 6-8, 9-12).")
    parser.add_argument("--emphasis", type=str, default=None, help="Optional emphasis (e.g., data-informed instruction).")
    parser.add_argument("--length", type=str, choices=["short", "long"], default="short", help="Level of expansion detail.")
    parser.add_argument("--style", type=str, choices=["bullets", "paragraph"], default="paragraph", help="Expanded scenario style.")
    rubric_group = parser.add_mutually_exclusive_group()
    rubric_group.add_argument("--rubric", dest="rubric", action="store_true", help="Include a rubric aligned to competencies after scenarios (default).")
    rubric_group.add_argument("--no-rubric", dest="rubric", action="store_false", help="Do not include the rubric.")
    parser.set_defaults(rubric=True)
    parser.add_argument("--rubric-only", action="store_true", help="Only print the rubric and exit.")
    roleplay_group = parser.add_mutually_exclusive_group()
    roleplay_group.add_argument("--roleplay", dest="roleplay", action="store_true", help="Generate role-play setups (default).")
    roleplay_group.add_argument("--no-roleplay", dest="roleplay", action="store_false", help="Disable role-play; use narrative scenarios.")
    parser.set_defaults(roleplay=True)

    args = parser.parse_args()

    if args.rubric_only:
        print(generate_rubric())
    else:
        for label in ["Current", "Gap", "Future"]:
            if args.roleplay:
                scenario = expand_roleplay_scenario(
                    label,
                    subject=args.subject,
                    grade_band=args.grade,
                    emphasis=args.emphasis,
                    length=args.length,
                    style=args.style,
                )
            else:
                scenario = (
                    expand_scenario(
                        label,
                        subject=args.subject,
                        grade_band=args.grade,
                        emphasis=args.emphasis,
                        length=args.length,
                        style=args.style,
                    )
                    if args.expanded
                    else generate_scenario(label)
                )
            print(f"\n{label} Scenario:\n{scenario}\n\nCompetencies covered in this scenario:")
            matched = match_competencies(scenario)
            for comp in matched:
                print(f"- {comp}")
                if args.rubric:
                    # Inline rubric immediately following each competency
                    comp_text = comp.strip('"')
                    lines = _rubric_lines_for_competency(comp_text)
                    for line in lines:
                        print(line)
        # Removed long rubric summary at end; rubric now appears inline per competency only.
