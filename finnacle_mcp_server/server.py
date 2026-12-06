"""FinnacleDesk's MCP server, built with FastMCP.

Each @mcp.tool() function becomes a tool the AI model can ask for. The model sees
the tool's name, its description (the docstring) and its inputs (the parameters),
so write the description for the model: what the tool returns, and in what format.
"""

import csv
import json
import logging
from pathlib import Path
from typing import Annotated

from dotenv import load_dotenv
from mcp.server.fastmcp import Context, FastMCP
from pydantic import BaseModel, Field

import handbook_search

load_dotenv()  # this server runs in its own process, so it loads .env itself
logger = logging.getLogger(__name__)

mcp = FastMCP("finnacle")


def asker_id_from(ctx: Context) -> str | None:
    """Who is asking. The desk puts it in the request's _meta; the model never sees it.

    _meta is an object, not a dictionary, so read it with getattr().
    """
    return getattr(ctx.request_context.meta, "asker_id", None)


class SearchHandbookInput(BaseModel):
    """The checked input of search_handbook."""
    question: str = Field(min_length=1, max_length=500)


@mcp.tool()
def search_handbook(
    question: Annotated[str, Field(min_length=1, max_length=500,
                                   description="The Finance policy question, as plain text of 1 to 500 characters.")],
    ctx: Context,
) -> str:
    """Search the FinWorks Finance Policy handbook.

    Input: question, plain text of 1 to 500 characters, for example "What is the meal limit for Grade 3?".
    Returns: a JSON list of up to 5 passages, best match first. Each passage has rule_id
    (for example FIN-001), title, text, source, and score (0 to 1). Cite rule IDs only from these passages.
    """
    logger.info("search_handbook called by %s", asker_id_from(ctx))
    checked = SearchHandbookInput(question=question)
    return json.dumps(handbook_search.search(checked.question), ensure_ascii=False)


# Module 3a: add the get_my_expense_claims tool below this line.


class GetMyExpenseClaimsInput(BaseModel):
    """Input model for get_my_expense_claims. Has no fields: the tool takes no arguments."""
    pass


@mcp.tool()
def get_my_expense_claims(ctx: Context) -> str:
    """Get the expense claims of the employee who is asking.

    Input: None. This tool takes no input at all.
    Returns: a JSON list of expense claims for the authenticated employee, sorted by submission
    date with newest first. Each claim has these fields:
    - claim_id: the claim's unique ID, for example "EXP-0033"
    - employee_id: the employee who submitted it, for example "E017"
    - expense_date: when the expense occurred, in YYYY-MM-DD format, for example "2026-12-07"
    - vendor: the vendor or merchant name, for example "The Bay Leaf"
    - category: expense category, for example "client_entertainment"
    - amount: expense amount in rupees, as an integer, for example 4200
    - status: claim status, for example "pending" or "approved"
    - submitted_on: when the claim was submitted, in YYYY-MM-DD format, for example "2026-12-08"

    If the employee has no claims, returns an empty list [].
    """
    # Step 4: Read the asker ID from request metadata (object, not dict)
    asker_id = getattr(ctx.request_context.meta, "asker_id", None)
    if not asker_id:
        raise ValueError("Missing asker information")
    
    # Step 5: Log the call to stderr (audit trail)
    logger.info("get_my_expense_claims called by %s", asker_id)
    
    # Step 6: Read and parse the CSV file
    csv_path = Path(__file__).parent.parent / "data" / "expense_claims.csv"
    with open(csv_path, "r", encoding="utf-8") as f:
        reader = csv.DictReader(f)
        claims = list(reader)
    
    # Step 7: Filter for the asker's claims only
    my_claims = [c for c in claims if c["employee_id"] == asker_id]
    
    # Step 8: Sort by submitted_on descending (newest first)
    my_claims.sort(key=lambda c: c["submitted_on"], reverse=True)
    
    # Step 9: Return as JSON
    return json.dumps(my_claims, ensure_ascii=False)

