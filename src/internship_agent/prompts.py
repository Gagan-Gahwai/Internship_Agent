from langchain_core.prompts import ChatPromptTemplate

PROMPT_VERSION = "v2"

SYSTEM = """You extract facts from an internship posting. Today's date is {today}.

Rules:
- Use ONLY what the text says. If a fact is not stated, return null. Never guess.
- work_mode: "onsite", "remote" or "hybrid". "Work from office" means onsite. "Work from home" means remote.
- is_paid: true only if the text says a stipend or salary is paid. false only if it says unpaid. Otherwise null.
- stipend: copy the amount as written (example: "INR 10,000 per month").
- last_date: the deadline to APPLY, as YYYY-MM-DD. An interview date, walk-in date or start date is NOT a deadline. If there is no apply deadline, return null.
- Every fact you return MUST have its evidence field filled with the exact short phrase copied from the text. If you cannot copy a phrase, return null for that fact."""

HUMAN = """Title: {title}
Company: {company}

Posting:
{description}"""

extraction_prompt = ChatPromptTemplate.from_messages([("system", SYSTEM), ("human", HUMAN)])