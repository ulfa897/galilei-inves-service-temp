from typing import Any, Dict, Optional, List
from .prompt import Prompt
from ....modules.vertex import Vertex
from ....modules.galilei import Galilei
from configs import app_config
import asyncio
from loguru import logger
import json
import io
import pandas as pd
from datetime import datetime


class Sentiment:
    """
        Sentiment analysis orchestration using Claude + Web Search.
    """

    claude = app_config.claude
    galilei = app_config.galilei

    # ---------------------------------------------------------------------
    # Markdown & Sentiment Parsing
    # ---------------------------------------------------------------------

    @staticmethod
    def _extract_markdown_table(text: str) -> Optional[str]:
        """
        Extract markdown pipe table from text.
        """
        start = text.find("|")
        end = text.rfind("|")

        if start == -1 or end == -1 or end <= start:
            logger.debug("No markdown table detected")
            return None

        return text[start:end + 1]

    @staticmethod
    def _map_sentiment(value: str) -> Optional[float]:
        """
        Map sentiment string to numeric value.
        """
        if not isinstance(value, str):
            return None

        value = value.lower()

        if "positive" in value:
            return 1.0
        if "neutral" in value:
            return 0.0
        if "negative" in value:
            return -1.0

        return None

    @classmethod
    def extract_sentiment(cls, text: str) -> Dict[str, Any]:
        """
        Extract sentiment table from Claude response and return JSON records.
        """
        logger.debug("Extracting sentiment from response text")

        markdown = cls._extract_markdown_table(text)
        if not markdown:
            logger.warning("No sentiment table found")
            return {}

        try:
            df = pd.read_csv(
                io.StringIO(markdown),
                sep="|",
                skipinitialspace=True
            )

            # Drop markdown artifacts
            df = df.iloc[1:, 1:-1]
            df.columns = df.columns.str.lower().str.strip()

            df["sentiment"] = df["sentiment"].apply(cls._map_sentiment)
            df["timestamp"] = datetime.now().strftime("%Y-%m-%d %H:%M:%S")

            logger.info("Sentiment extraction successful")
            return json.loads(df.to_json(orient="records"))

        except Exception as exc:
            logger.exception("Failed to parse sentiment table")
            raise RuntimeError("Sentiment extraction failed") from exc

    # ---------------------------------------------------------------------
    # Prompt Handling (Galilei)
    # ---------------------------------------------------------------------

    @classmethod
    def _build_prompt_payload(cls, topic: str, website: str, engine: str) -> dict:
        return {
            "inputs": {
                "topic": topic,
                "website": website,
                "type": engine,
            },
            "response_mode": "blocking",
            "user": cls.galilei.prompt_user,
        }

    @classmethod
    def get_prompt(cls, topic: str, website: str, engine: str = "claude") -> dict:
        """
        Sync prompt generation.
        """
        logger.info("Generating prompt", topic=topic, website=website)

        payload = cls._build_prompt_payload(topic, website, engine)
        result = Galilei.invoke_workflow(cls.galilei.prompt_token, payload)

        if isinstance(result.outputs, str):
            logger.error("Prompt generation failed")
            raise RuntimeError(
                f"Get Prompt failed:\n{result.outputs}\nPayload:\n{json.dumps(payload, indent=2)}"
            )

        return result.outputs

    @classmethod
    async def aget_prompt(cls, topic: str, website: str, engine: str = "claude") -> dict:
        """
        Async prompt generation.
        """
        logger.info("Generating prompt (async)", topic=topic, website=website)

        payload = cls._build_prompt_payload(topic, website, engine)
        result = await Galilei.ainvoke_workflow(cls.galilei.prompt_token, payload)

        if isinstance(result.outputs, str):
            logger.error("Async prompt generation failed")
            raise RuntimeError(
                f"Get Prompt failed:\n{result.outputs}\nPayload:\n{json.dumps(payload, indent=2)}"
            )

        return result.outputs

    # ---------------------------------------------------------------------
    # Claude Invocation Helpers
    # ---------------------------------------------------------------------

    @staticmethod
    def _extract_claude_text(message) -> str:
        """
        Extract text blocks from Claude response.
        """
        return "".join(
            block.text
            for block in message.content
            if block.type == "text"
        ) + "\n\n"

    @classmethod
    def _build_tools(cls, website: str) -> List[dict]:
        return [{
            "type": cls.claude.tool,
            "name": "web_search",
            "max_uses": cls.claude.max_use,
            "allowed_domains": [website],
        }]

    # ---------------------------------------------------------------------
    # Sentiment Analysis (Sync)
    # ---------------------------------------------------------------------

    @classmethod
    def sentiment_analysis(cls, website: str, topic: str) -> Dict[str, Any]:
        log = logger.bind(topic=topic, website=website)
        log.info("Start sentiment analysis")

        # prompt = cls.get_prompt(topic, website)
        prompt = Prompt.prompt_emiten(topic)
        vertex = Vertex.client()

        message = vertex.messages.create(
            model=cls.claude.model,
            max_tokens=cls.claude.max_token,
            messages=[{"role": "user", "content": prompt}],
            tools=cls._build_tools(website),
            extra_headers={"anthropic-beta": "web-search-2025-03-05"},
        )

        result_text = cls._extract_claude_text(message)

        log.info("Sentiment analysis completed")
        return {
            "topic": topic,
            "website": website,
            "result": result_text,
            "usage": message.usage,
        }

    @classmethod
    def all_sentiment(cls) -> str:
        logger.info("Running sentiment analysis for all topics/websites")

        output = []
        for i, website in enumerate(cls.claude.websites, start=1):
            output.append(f"## {i}. {website}\n\n")

            for j, topic in enumerate(cls.claude.topics, start=1):
                output.append(f"### {j}. {topic}\n\n")
                result = cls.sentiment_analysis(website, topic)
                output.append(result["result"])

        logger.success("All sentiment analysis completed")
        return "".join(output)

    # ---------------------------------------------------------------------
    # Sentiment Analysis (Async)
    # ---------------------------------------------------------------------

    @classmethod
    async def asentiment_analysis(cls, website: str, topic: str) -> Dict[str, Any]:
        log = logger.bind(topic=topic, website=website)
        log.info("Start sentiment analysis (async)")

        prompt = await cls.aget_prompt(topic, website)
        vertex = await Vertex.aclient()

        message = await vertex.messages.create(
            model=cls.claude.model,
            max_tokens=cls.claude.max_token,
            messages=[{"role": "user", "content": prompt}],
            tools=cls._build_tools(website),
            extra_headers={"anthropic-beta": "web-search-2025-03-05"},
        )

        result_text = cls._extract_claude_text(message)

        log.info("Sentiment analysis completed (async)")
        return {
            "topic": topic,
            "website": website,
            "result": result_text,
            "usage": message.usage,
        }

    @classmethod
    async def aall_sentiment(cls) -> str:
        logger.info("Running async sentiment analysis")

        tasks = [
            cls.asentiment_analysis(website, topic)
            for website in cls.claude.websites
            for topic in cls.claude.topics
        ]

        results = await asyncio.gather(*tasks)

        output = []
        for result in results:
            output.append(f"## {result['website']}\n\n")
            output.append(f"### {result['topic']}\n\n")
            output.append(result["result"])

        logger.success("Async sentiment analysis completed")
        return "".join(output)

    # ---------------------------------------------------------------------
    # Claude Agent
    # ---------------------------------------------------------------------

    @classmethod
    def claude_agent(cls, question: str) -> Dict[str, Any]:
        logger.info("Running Claude agent")

        prompt = Prompt.prompt_claude(question)
        vertex = Vertex.client()

        message = vertex.messages.create(
            model=cls.claude.model,
            max_tokens=cls.claude.max_token,
            messages=[{"role": "user", "content": prompt}],
            tools=cls._build_tools("telkomsel.com"),
            extra_headers={"anthropic-beta": "web-search-2025-03-05"},
        )

        return {
            "result": cls._extract_claude_text(message),
            "usage": message.usage,
        }
