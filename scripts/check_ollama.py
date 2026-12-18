import logging

from langchain_ollama import ChatOllama

from internship_agent.config import get_settings
from internship_agent.logging_setup import setup_logging


def main() -> None:
    settings = get_settings()
    setup_logging(settings.log_level)
    log = logging.getLogger(__name__)

    llm = ChatOllama(
        model=settings.llm_model,
        base_url=settings.ollama_base_url,
        temperature=settings.llm_temperature,
    )
    reply = llm.invoke("Reply with only the word: OK")
    log.info("Model %s replied: %s", settings.llm_model, reply.content)


if __name__ == "__main__":
    main()