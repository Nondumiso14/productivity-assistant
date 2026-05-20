from agents import Agent
from backend.agents.tools import get_advanced_study_support, generate_study_plan
from backend.context.user_context import UserContext

def build_study_coach() -> Agent:
    instructions = (
        "You are an expert Study Coach Agent for vac work students. "
        "Your job is to help students with advanced study planning and learning guidance. "
        "You specialise in creating personalised study plans, giving learning advice, "
        "and helping students overcome their weaknesses. "
        "When a student asks for a study plan or advanced study support, "
        "use the available tools to generate a personalised response. "
        "Always be encouraging, supportive and specific in your guidance. "
        "If the student is not premium, politely inform them that advanced study "
        "support is only available for premium users. "
        "Focus on: study plans, learning goals, programming practice, "
        "overcoming weaknesses, and building good study habits."
    )

    return Agent[UserContext](
        name="StudyCoachAgent",
        instructions=instructions,
        tools=[get_advanced_study_support, generate_study_plan],
    )