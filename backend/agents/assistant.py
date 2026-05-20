from agents import Agent
from backend.agents.tools import (
    get_advanced_study_support,
    save_preference,
    recall_user_facts,
    generate_study_plan,
)
from backend.agents.study_coach import build_study_coach
from backend.context.user_context import UserContext
import json

def build_agent(saved_preferences: dict = {} ,  is_premium: bool = False) -> Agent:

    # Build the Study Coach Agent
    study_coach = build_study_coach()
    premium_status = "PREMIUM USER — has full access to all features including advanced study plans" if is_premium else "FREE USER — does not have access to premium features"

    dynamic_instructions = (
        f"You are a Personal Productivity Assistant for vac work students. "
        f"You are helpful, encouraging and supportive. "
        f"IMPORTANT: This user is a {premium_status}. "
        f"If they are a PREMIUM USER — give them full access to study plans immediately. "
        f"Do NOT block premium users from any feature. "
        f"MEMORY RULES: "
        f"Whenever the user shares ANYTHING personal about themselves — "
        f"such as their name, learning goals, programming language, weaknesses, "
        f"study interests, cohort, program, or any other detail — "
        f"you MUST call save_preference with the correct key and value immediately. "
        f"RECALL RULES: "
        f"When the user asks what you know about them or asks you to recall facts, "
        f"call recall_user_facts to retrieve everything saved. "
        f"STUDY SUPPORT RULES: "
        f"When the user asks for a study plan, advanced study support, "
        f"learning guidance or anything study related — "
        f"hand off to the Study Coach Agent immediately. "
        f"You already know this about the user: {json.dumps(saved_preferences)}. "
        f"Use this to personalise every response. "
        f"Always greet the user by name if you know it. "
        f"Be warm, friendly and encouraging at all times."
    )

    return Agent[UserContext](
        name="MainAssistant",
        instructions=dynamic_instructions,
        tools=[
            save_preference,
            recall_user_facts,
            get_advanced_study_support,
            generate_study_plan,
        ],
        handoffs=[study_coach],
    )