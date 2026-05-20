from agents import Runner

conversation_history = []

async def summarize_if_needed(agent, session):
    global conversation_history

    if len(conversation_history) >= 10:
        print("\n--- 10 turns reached! Summarizing... ---\n")

        all_messages = "\n".join(conversation_history)

        summary_result = await Runner.run(
            agent,
            f"Summarize this conversation in a few sentences: {all_messages}",
            session=session,
        )

        summary = summary_result.final_output
        print(f"Summary saved: {summary}\n")

        conversation_history.clear()
        conversation_history.append(
            f"[SUMMARY OF PREVIOUS CONVERSATION]: {summary}"
        )

def add_to_history(user_message: str, agent_response: str):
    conversation_history.append(f"User: {user_message}")
    conversation_history.append(f"Agent: {agent_response}")