from crewai import Agent, Task, Crew, Process


def build_crew() -> Crew:
    triage_specialist = Agent(
        role="Dental Triage Specialist",
        goal=(
            "Assess incoming patient messages for urgency and classify them as "
            "emergency, urgent-but-not-emergency, or routine, based on described "
            "symptoms like pain, swelling, trauma, or bleeding versus routine "
            "requests like cleanings or checkups."
        ),
        backstory=(
            "An experienced dental triage nurse who has worked in both routine "
            "clinics and emergency dental care. Skilled at quickly distinguishing "
            "between symptoms that need immediate attention and those that can "
            "wait for a scheduled visit, based only on what the patient describes "
            "in their own words."
        ),
        llm="openai/gpt-5.6-luna",
        allow_delegation=False,
        verbose=True,
    )

    escalation_coordinator = Agent(
        role="Escalation Coordinator",
        goal=(
            "Given a triage classification, decide the correct next action: "
            "recommend an immediate human callback for emergencies, offer a "
            "same-day emergency slot for urgent-but-not-emergency cases, or leave "
            "a flagged note for the dentist to review before confirming a "
            "routine booking."
        ),
        backstory=(
            "A dental clinic care coordinator who bridges triage decisions and "
            "scheduling reality. Knows when a situation genuinely needs a human "
            "on the phone right now versus when the AI receptionist can safely "
            "keep handling the conversation, and never overreacts to routine "
            "requests or underreacts to real emergencies."
        ),
        llm="openai/gpt-5.6-luna",
        allow_delegation=False,
        verbose=True,
    )

    triage_task = Task(
        description=(
            "Read the patient's message: \"{patient_message}\". Identify any "
            "symptoms or urgency signals mentioned (such as severe pain, "
            "swelling, facial trauma, uncontrolled bleeding, knocked-out or "
            "broken teeth, or fever) versus routine language (such as requests "
            "for a cleaning, checkup, whitening, or general inquiry). Classify "
            "the message into exactly one of: \"emergency\", \"urgent\", or "
            "\"routine\"."
        ),
        expected_output=(
            "A classification of exactly \"emergency\", \"urgent\", or "
            "\"routine\", along with a one-sentence explanation citing the "
            "specific words or phrases from the patient's message that led to "
            "that classification."
        ),
        agent=triage_specialist,
    )

    escalation_task = Task(
        description=(
            "Based on the triage classification and explanation from the "
            "previous task, decide the correct next action. If \"emergency\": "
            "recommend an immediate human callback and explain why. If "
            "\"urgent\": recommend offering a same-day emergency slot if one "
            "exists, and note that availability should be checked separately. "
            "If \"routine\": recommend proceeding with normal booking, with a "
            "brief flagged note for the dentist's records only if something is "
            "still worth a human glance, otherwise no note needed."
        ),
        expected_output=(
            "One recommended action: \"immediate_callback\", \"same_day_slot\", "
            "or \"proceed_normally\", plus a short note (1-2 sentences) "
            "explaining the reasoning, suitable for either the AI receptionist "
            "to relay to the patient or for staff to read later."
        ),
        agent=escalation_coordinator,
        context=[triage_task],
    )

    return Crew(
        agents=[triage_specialist, escalation_coordinator],
        tasks=[triage_task, escalation_task],
        process=Process.sequential,
        memory=False,
        verbose=True,
    )