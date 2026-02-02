
class Prompt:

    @classmethod
    def prompt_emiten(cls, topic: str) -> str:
        header = (
            "Act as a {topic} Sentiment Analyzer.\n"
            "Search for the latest 5 news or report {topic}-related articles in 2026.\n\n"
            "Provide your response in this exact format:\n\n"
            "### OUTPUT FORMAT\n"
        )

        table = (
            "| Published Date | Title | News Summary | Topic | URL | Sentiment |\n"
            "| :--- | :--- | :--- | :--- | :--- | :--- |\n"
            "| [YYYY-MM-DD] | [Title of Document/Article] | "
            "[3-5 sentence technical summary] | {topic} | "
            "[Source URL] | [Positive/Negative/Neutral] |\n"
        )

        return (header + table).format(topic=topic)

    @classmethod
    def prompt_claude(cls, question: str) -> str:
        header = (
            "You are a Sentiment Analyzer specialized in analyzing news articles.\n"
            "The user question is: {question}.\n\n"
            "You MUST strictly follow the instructions below when answering it.\n"
        )
        task= (
            "Your task is to answer the user question by:\n"
            "1. Finding relevant and recent 5 news articles related to the topic mentioned in the question.\n"
            "2. If the question mentions specific websites, ONLY use articles from those websites.\n"
            "3. If the question does NOT mention any date or time range, use the LATEST available articles.\n"
            "4. If the question mentions a comparison between two websites, retrieve articles from BOTH websites"
            "and include them in the same result table.\n"
            "5. Analyze the sentiment of each article based on its overall tone:\n"
            "- Positive: optimistic, beneficial, growth-oriented, favorable impact\n"
            "- Negative: pessimistic, harmful, loss, controversy, decline\n"
            "- Neutral: factual, balanced, or unclear sentiment\n\n"
            "For each article:\n"
            "- Generate a concise summary of **3-5 sentences**\n\n"
        )

        table = (
            "| Published Date | Title | News Summary | Topic | URL | Sentiment |\n"
            "| :--- | :--- | :--- | :--- | :--- | :--- |\n"
            "| [YYYY-MM-DD] | [Title of Document/Article] | "
            "[3-5 sentence technical summary] | [Main topic] | "
            "[Source URL] | [Positive/Negative/Neutral] |\n"
        )

        return (header + task + table).format(question=question)
