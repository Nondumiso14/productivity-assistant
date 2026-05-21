# ============================================================
# TOOLS
# These are the functions the AI agent can call.
# Think of them like buttons the agent can press.
# Each tool does a specific job.
# ============================================================

from agents import RunContextWrapper, function_tool
from backend.context.user_context import UserContext

# ============================================================
# TOOL 1: save_preference
# ============================================================
@function_tool
def save_preference(ctx: RunContextWrapper[UserContext], key: str, value: str) -> str:
    """Save any user preference or fact. Use this whenever the user shares
    personal information such as their name, learning goals, programming
    language, weaknesses, study interests, cohort, or anything else."""

    ctx.context.preferences[key] = value

    key_lower = key.lower()
    if "goal" in key_lower:
        ctx.context.learning_goals = value
    elif "language" in key_lower or "programming" in key_lower:
        ctx.context.programming_language = value
    elif "weakness" in key_lower or "challenge" in key_lower or "struggle" in key_lower:
        ctx.context.weaknesses = value
    elif "interest" in key_lower or "topic" in key_lower:
        ctx.context.study_interests = value
    elif "cohort" in key_lower or "program" in key_lower:
        ctx.context.cohort = value

    return f"Got it! I have saved your {key} as {value}."

# ============================================================
# TOOL 2: recall_user_facts
# ============================================================
@function_tool
def recall_user_facts(ctx: RunContextWrapper[UserContext]) -> str:
    """Recall everything saved about the user."""
    user = ctx.context
    prefs = user.preferences

    if not prefs:
        return "I do not have any saved information about you yet. Tell me about yourself!"

    facts = f"Here is what I know about you, {user.user_id}:\n"
    for key, value in prefs.items():
        facts += f"- {key}: {value}\n"

    if user.learning_goals:
        facts += f"- Learning goals: {user.learning_goals}\n"
    if user.programming_language:
        facts += f"- Programming language: {user.programming_language}\n"
    if user.weaknesses:
        facts += f"- Weaknesses: {user.weaknesses}\n"
    if user.study_interests:
        facts += f"- Study interests: {user.study_interests}\n"
    if user.cohort:
        facts += f"- Cohort: {user.cohort}\n"

    return facts

# ============================================================
# HELPER: standard_study_plan
# NOT a tool — just a helper function called by other tools
# No @function_tool decorator here
# ============================================================
def standard_study_plan(user) -> str:
    language = user.programming_language or "your chosen language"
    goals = user.learning_goals or "your learning goals"

    return (
        f"BASIC STUDY PLAN FOR {user.user_id.upper()}\n"
        f"{'='*40}\n\n"
        f"Week 1-2: Get the fundamentals right\n"
        f"- Study {language} basics every day\n"
        f"- Complete at least one small exercise daily\n\n"
        f"Week 3-4: Build something small\n"
        f"- Apply what you learned in a mini project\n"
        f"- Review your notes from week 1-2\n\n"
        f"Daily routine:\n"
        f"- Morning: 30 minutes of theory\n"
        f"- Afternoon: 1 hour of practice\n"
        f"- Evening: Review what you learned\n\n"
        f"{'='*40}\n"
        f"UPGRADE TO PREMIUM TO UNLOCK:\n"
        f"✦ Personalised week by week study plan\n"
        f"✦ Daily goals and activities tailored to you\n"
        f"✦ Specific guidance on your weaknesses\n"
        f"✦ Time allocations per study session\n"
        f"✦ Study Coach Agent for advanced support\n\n"
        f"You are working towards {goals} — "
        f"a Premium plan would help you get there faster!"
    )

# ============================================================
# HELPER: advanced_study_plan
# NOT a tool — just a helper function called by other tools
# No @function_tool decorator here
# ============================================================
def advanced_study_plan(user) -> str:
    language = user.programming_language or "Python"
    goals = user.learning_goals or "become a professional developer"
    weaknesses = user.weaknesses or "general programming concepts"
    interests = user.study_interests or "software development"

    return (
        f"PREMIUM STUDY PLAN FOR {user.user_id.upper()}\n"
        f"{'='*40}\n\n"
        f"WEEK 1: FOUNDATIONS AND KEY CONCEPTS\n"
        f"{'-'*40}\n"
        f"Day 1-2 | Review Key Concepts\n"
        f"Goal: Understand your current level in {language}\n"
        f"Activities:\n"
        f"  • Review core {language} concepts and syntax\n"
        f"  • Make notes on areas you find difficult\n"
        f"  • Focus area: {weaknesses}\n"
        f"Time: 45 minutes per day\n\n"
        f"Day 3-4 | Organise Study Materials\n"
        f"Goal: Set up a structured learning framework\n"
        f"Activities:\n"
        f"  • Divide {language} topics into sections\n"
        f"  • Label each section by difficulty\n"
        f"  • Create a notes folder for each topic\n"
        f"Time: 30 minutes per day\n\n"
        f"Day 5 | Self Reflection\n"
        f"Goal: Identify gaps in your knowledge\n"
        f"Activities:\n"
        f"  • Write down what you understand well\n"
        f"  • Write down what needs more work\n"
        f"  • Set goals for Week 2\n"
        f"Time: 30 minutes\n\n"
        f"{'='*40}\n"
        f"WEEK 2: IN-DEPTH REVIEW AND PRACTICE\n"
        f"{'-'*40}\n"
        f"Day 1-2 | Summarise Key Points\n"
        f"Goal: Reinforce essential {language} concepts\n"
        f"Activities:\n"
        f"  • Summarise each topic with key points\n"
        f"  • Focus on: {weaknesses}\n"
        f"  • Create flashcards for important concepts\n"
        f"Time: 45 minutes per day\n\n"
        f"Day 3-4 | Visual Learning and Projects\n"
        f"Goal: Apply knowledge through building\n"
        f"Activities:\n"
        f"  • Build a small project using {language}\n"
        f"  • Draw diagrams of how your code works\n"
        f"  • Explore: {interests}\n"
        f"Time: 60 minutes per day\n\n"
        f"Day 5 | Review and Assessment\n"
        f"Goal: Test your comprehension and recall\n"
        f"Activities:\n"
        f"  • Answer practice questions on {language}\n"
        f"  • Identify remaining gaps\n"
        f"  • Plan Week 3 based on results\n"
        f"Time: 30 minutes\n\n"
        f"{'='*40}\n"
        f"WEEK 3-4: PROJECT AND GOAL ACHIEVEMENT\n"
        f"{'-'*40}\n"
        f"Goal: Work directly towards {goals}\n"
        f"Activities:\n"
        f"  • Build a full project in {language}\n"
        f"  • Document your code and learnings\n"
        f"  • Share your project for feedback\n"
        f"Time: 90 minutes per day\n\n"
        f"{'='*40}\n"
        f"DAILY ROUTINE\n"
        f"{'-'*40}\n"
        f"Morning   | 30 min  | Theory and reading\n"
        f"Afternoon | 60 min  | Coding practice\n"
        f"Evening   | 20 min  | Review and reflection\n\n"
        f"Remember: Consistency beats intensity every time!\n"
        f"You are on your way to: {goals}"
    )

# ============================================================
# TOOL 3: get_advanced_study_support
# This IS a tool — has @function_tool decorator
# Calls the helper functions above
# ============================================================
@function_tool
def get_advanced_study_support(ctx: RunContextWrapper[UserContext]) -> str:
    """Provide advanced study support only for premium users."""
    print(f"DEBUG — is_premium: {ctx.context.is_premium}")
    if ctx.context.is_premium is not True:
        return standard_study_plan(ctx.context)
    return advanced_study_plan(ctx.context)

# ============================================================
# TOOL 4: generate_study_plan
# This IS a tool — has @function_tool decorator
# Main entry point for all study plan requests
# ============================================================
@function_tool
def generate_study_plan(ctx: RunContextWrapper[UserContext]) -> str:
    """Generate a study plan. Premium users get advanced plans,
    free users get a basic plan with upgrade information."""
    print(f"DEBUG generate_study_plan — is_premium: {ctx.context.is_premium}")
    if ctx.context.is_premium is not True:
        return standard_study_plan(ctx.context)
    return advanced_study_plan(ctx.context)