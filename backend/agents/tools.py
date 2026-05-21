# ============================================================
# TOOLS
# Functions the AI agent can call.
# Updated with goal management and better study support.
# ============================================================

from agents import RunContextWrapper, function_tool
from backend.context.user_context import UserContext, GoalItem
import uuid

# ============================================================
# TOOL 1: save_preference
# Saves any personal fact the user shares
# ============================================================
@function_tool
def save_preference(ctx: RunContextWrapper[UserContext], key: str, value: str) -> str:
    """Save any user preference or fact. Use whenever the user shares
    personal information such as programming language, weaknesses,
    study interests, cohort, or anything else about themselves."""

    ctx.context.preferences[key] = value

    key_lower = key.lower()
    if "language" in key_lower or "programming" in key_lower:
        ctx.context.programming_language = value
    elif "weakness" in key_lower or "challenge" in key_lower or "struggle" in key_lower:
        ctx.context.weaknesses = value
    elif "interest" in key_lower or "topic" in key_lower:
        ctx.context.study_interests = value
    elif "cohort" in key_lower or "program" in key_lower:
        ctx.context.cohort = value

    return f"Got it! I have saved your {key} as {value}."

# ============================================================
# TOOL 2: add_learning_goal
# Adds a new learning goal to the user's goal list
# ============================================================
@function_tool
def add_learning_goal(ctx: RunContextWrapper[UserContext], goal: str, category: str = "general") -> str:
    """Add a new learning goal for the user.
    Category can be: career, language, project, skill, certification, or general.
    Use this whenever the user mentions something they want to achieve or learn."""

    new_goal = GoalItem(
        id=str(uuid.uuid4()),
        goal=goal,
        category=category,
        is_completed=False
    )
    ctx.context.goals.append(new_goal)

    return (
        f"Goal added! '{goal}' has been added to your learning goals "
        f"under the '{category}' category. "
        f"You now have {len(ctx.context.goals)} goal(s) in total."
    )

# ============================================================
# TOOL 3: complete_learning_goal
# Marks a learning goal as completed
# ============================================================
@function_tool
def complete_learning_goal(ctx: RunContextWrapper[UserContext], goal_text: str) -> str:
    """Mark a learning goal as completed when the user says they have
    achieved or finished something."""

    for goal in ctx.context.goals:
        if goal_text.lower() in goal.goal.lower():
            goal.is_completed = True
            return (
                f"Congratulations! '{goal.goal}' has been marked as completed. "
                f"That is a great achievement — well done!"
            )

    return f"I could not find a goal matching '{goal_text}'. Please check your goal list."

# ============================================================
# TOOL 4: recall_user_facts
# Returns everything saved about the user including all goals
# ============================================================
@function_tool
def recall_user_facts(ctx: RunContextWrapper[UserContext]) -> str:
    """Recall everything saved about the user including
    their preferences, goals and study profile."""

    user = ctx.context

    if not user.preferences and not user.goals:
        return "I do not have any saved information about you yet. Tell me about yourself!"

    facts = f"Here is everything I know about you, {user.user_id}:\n\n"

    # General preferences
    if user.preferences:
        facts += "PROFILE:\n"
        for key, value in user.preferences.items():
            facts += f"  - {key}: {value}\n"

    # Study specific
    if user.programming_language:
        facts += f"  - Programming language: {user.programming_language}\n"
    if user.weaknesses:
        facts += f"  - Areas to improve: {user.weaknesses}\n"
    if user.study_interests:
        facts += f"  - Study interests: {user.study_interests}\n"
    if user.cohort:
        facts += f"  - Cohort: {user.cohort}\n"

    # Goals
    facts += f"\nLEARNING GOALS:\n"
    facts += user.get_goals_summary()

    return facts

# ============================================================
# HELPER: standard_study_plan
# Basic plan for free users
# ============================================================
def standard_study_plan(user) -> str:
    language = user.programming_language or "your chosen language"
    active_goals = user.get_active_goals()
    goals_text = "\n".join([f"  • {g.goal}" for g in active_goals]) if active_goals else "  • No goals set yet"

    return (
        f"BASIC STUDY PLAN FOR {user.user_id.upper()}\n"
        f"{'='*40}\n\n"
        f"YOUR ACTIVE GOALS:\n"
        f"{goals_text}\n\n"
        f"WEEK 1-2: Get the fundamentals right\n"
        f"- Study {language} basics every day\n"
        f"- Complete at least one small exercise daily\n\n"
        f"WEEK 3-4: Build something small\n"
        f"- Apply what you learned in a mini project\n"
        f"- Review your notes from week 1-2\n\n"
        f"DAILY ROUTINE:\n"
        f"- Morning: 30 minutes of theory\n"
        f"- Afternoon: 1 hour of practice\n"
        f"- Evening: Review what you learned\n\n"
        f"{'='*40}\n"
        f"UPGRADE TO PREMIUM TO UNLOCK:\n"
        f"✦ Personalised plan for EACH of your goals\n"
        f"✦ Week by week breakdown with daily activities\n"
        f"✦ Specific guidance on your weaknesses\n"
        f"✦ Goal progress tracking and recommendations\n"
        f"✦ Study Coach Agent for advanced support\n\n"
        f"Premium unlocks a plan built around YOU — not a template."
    )

# ============================================================
# HELPER: advanced_study_plan
# Detailed plan for premium users — covers all active goals
# ============================================================
def advanced_study_plan(user) -> str:
    language = user.programming_language or "Python"
    weaknesses = user.weaknesses or "general programming concepts"
    interests = user.study_interests or "software development"
    active_goals = user.get_active_goals()

    # Build a section for each active goal
    goals_section = ""
    if active_goals:
        for i, goal in enumerate(active_goals, 1):
            goals_section += (
                f"GOAL {i}: {goal.goal.upper()} [{goal.category}]\n"
                f"{'-'*40}\n"
                f"Week 1: Research and understand the fundamentals of {goal.goal}\n"
                f"Week 2: Apply through practice exercises and small projects\n"
                f"Week 3: Build a project that demonstrates {goal.goal}\n"
                f"Week 4: Review, refine and document your progress\n\n"
            )
    else:
        goals_section = "No active goals set. Add goals to get a personalised plan!\n\n"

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
        f"  • Set targets for Week 2\n"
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
        f"GOAL-SPECIFIC PLANS\n"
        f"{'-'*40}\n"
        f"{goals_section}"
        f"{'='*40}\n"
        f"DAILY ROUTINE\n"
        f"{'-'*40}\n"
        f"Morning   | 30 min  | Theory and reading\n"
        f"Afternoon | 60 min  | Coding practice\n"
        f"Evening   | 20 min  | Review and reflection\n\n"
        f"Remember: Consistency beats intensity every time!\n"
        f"Active goals: {len(active_goals)}"
    )

# ============================================================
# TOOL 5: generate_study_plan
# Main entry point for all study plan requests
# ============================================================
@function_tool
def generate_study_plan(ctx: RunContextWrapper[UserContext]) -> str:
    """Generate a personalised study plan based on the user's goals,
    programming language and weaknesses.
    Premium users get a detailed plan covering all their goals.
    Free users get a basic plan with an upgrade message."""

    if ctx.context.is_premium is not True:
        return standard_study_plan(ctx.context)
    return advanced_study_plan(ctx.context)

# ============================================================
# TOOL 6: get_advanced_study_support
# Returns study support — premium only
# ============================================================
@function_tool
def get_advanced_study_support(ctx: RunContextWrapper[UserContext]) -> str:
    """Provide advanced study support only for premium users."""
    if ctx.context.is_premium is not True:
        return standard_study_plan(ctx.context)
    return advanced_study_plan(ctx.context)