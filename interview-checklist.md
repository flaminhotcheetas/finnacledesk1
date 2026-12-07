# Your interview checklist

Eight questions an interviewer is likely to ask about a project like this. At the end of each module, fill in the rows that module covers, **from your own build**: the file that does it, what you saw in a done check, and one number from the steps under a reply or from LangSmith. By the end of Module 6, this page is your script.

Page 01 copies this file into your `FinnacleDesk` project; fill it in there. Git saves it with your work, and the starters never overwrite it.

Some answers come from what **you** built, and some from the full FinnacleDesk your facilitator shows. Say which is which: "I built the claims tool; the full version adds an allow-list of tools" is a strong, honest answer.

| # | The question | Modules that give you the answer | What to point to |
|---|---|---|---|
| 1 | Walk me through your architecture. Why this many parts? | 1, 3a, 3b, 6 | The chat page, the server, `handle()`, the agent and its tools; what you would not add, and why |
| 2 | How do you know the AI's answer is right? | 2, 6 | The rule ID quoted from the search; the code that removes a made-up rule ID; your evals |
| 3 | What is the agent not allowed to do, and how is that enforced? | 3a, 3b, 4, 5 | The claims tool with no employee-ID input; the refusal before any AI call; the 4-call limit; the code deciding the claim; the manager's approval |
| 4 | What happens when the model's API fails or limits you? | 1 | Three tries with a growing wait, then an apology; the Wi-Fi done check |
| 5 | What data goes to the model, and should it? | 1, 3a | Made-up data only; keys in `.env`; the asker never taken from the message |
| 6 | Which data structure or algorithm does your system rely on, and why? | 2, 3b, 4, 5 | See the table below |
| 7 | What does one answer cost, and how slow is it? | 1 to 4, 6 | The tokens and seconds under a reply; the cost in LangSmith; why Module 3b needs two or three AI calls; the cost and latency lines in your eval report |
| 8 | What did you build, and how did you work? | All | Your Git tags; the piece you built in each module and what was given; Kiro's notes in `guide-history`; one Kiro recommendation you rejected, and why |

## The data structures and algorithms in your build (question 6)

| Module | Where | What it is | Why it matters |
|---|---|---|---|
| 1 | The retries | A wait that doubles each time (exponential backoff) | Gives a busy service room to recover |
| 2 | The handbook search | Vectors compared by similarity; the best k kept (top-k) | Finds meaning, not matching words |
| 2 | The rule-ID check | A set of the IDs the search returned | Membership is checked in one step, however many rules there are |
| 3b | The agent | A graph: a model step, a tool step, and an edge that checks the limits | The path is fixed and testable; it can't loop forever |
| 3b | The guard | A pattern match on staff IDs, before any AI call | No wording can reach the model with someone else's ID |
| 4 | The rule card | A decision table, read from a file | A limit changes without a code change |
| 4 | The duplicate check | A set of (vendor, date) pairs from the employee's earlier claims | Each duplicate check is one lookup, however many claims there are |
| 5 | The claim's life | A state machine: waiting, then approved or rejected | No claim can skip a step or go back |
| 5 | Exactly once | One conditional update, with a signature (a hash) on the link | The first click wins; a changed link is refused |

## Your notes

For each question, write two or three sentences in your own words, with one real number or file name from your build.

  

1. 
[3b]Basically, the chat page sends messages to handle() on the server, which checks our code guard first and then runs a LangGraph agent using MCP tools like search_handbook and get_my_expense_claims. 
[6]the evals architecture has three layers : scenarios.yaml,  test_evals.py, conftest.py 

2 .Basically, we ground the AI in real search results so it has to quote exact rule IDs, and our code strips out any IDs it hallucinates or makes up. Plus, we run automated evals against a test set before deploying just to be sure its accurate.   
[6]each eval case specifies expectation that the runner checks against what actually happened. the runner also checks for 2 mistakes evertime : wrong auto approvals and data leaks

3. So the agent cant view other peoples' claims, loop forever, or approve money on its own. We enforce this in code rather than prompts, where the tool has no employee ID input, a pre-check blocks other staff IDs before calling the AI, and theres a hard cap of 4 tool calls. At the end of the day, regular rule code decides the claim and a human manager has to approve it. 
[3b] The agent cant view other peoples' claims, loop forever, or approve payouts on its own.
[4] The AI is only allowed to read the receipt text and cannot approve, reject, or forward a claim on its own. Instead, decide_claim() uses pure Python code with no AI calls to check three fixed rules (meal limit, deadline, and duplicates), which prevents fake instructions on a receipt from tricking the system.
[5]the manager's approval link cannot be forged or altered. each link carries a signature made with a secret key which onlu the server holds.

4. When the API fails or rate limits us, the system just retries a few times with a slightly longer wait each time so it doesnt overload the server. If all tries fail, or if the Wi-Fi drops, it catches the error and gives a polite apology message instead of crashing.

5.

6. We basically match the right data structure to each job, like vector search to find rules by meaning, hash sets to instantly check rule IDs and duplicate claims, and exponential backoff for retries. For control flow, we use a bounded graph to stop infinite loops, pattern matching to block bad IDs upfront, decision tables for easy rule updates, and a state machine so claims only move forward once.
[3b]match the right tool to each job, like vector search for handbook rules, hash sets for instant rule ID and duplicate checks, and exponential backoff for retries.
[4]The system stores past claims as cleaned (vendor, date) pairs in a set for instant lookups instead of scanning the whole history.
[5]HMAC-SHA256 proves that a link came from the server and hasnt been tampered with. the secret key stays on the server, the signature travels in the link. forgery is impossible because changing any part of the link produces a different signature entirely. 

7. The cost is just based on input and output tokens, which we track in LangSmith and our eval reports
[4]Filing a receipt uses just one AI call to read the image (1,533 tokens in 1.49 seconds), while the final decision runs in pure Python with zero AI cost in 0.07 seconds.
[6]in replay mode, answers cost nothing and are presented instantly because they are pre recorded. when i tried live recording the answers, the latency was 3.73 seconds per case on averave. 


8.built gemini_calls, RAG, claims tools, guard and agent, langGraph agent on top of the starter code, deciding a claim in a code, manager decision terminal, evaluations in continuous integration. 
[1]LLM Integration
I integrated the Gemini API into FinnacleDesk to answer user queries. I implemented retry mechanisms, error handling and token usage tracking to make the application more reliable.

[2]Retrieval-Augmented Generation (RAG)
I implemented RAG to retrieve relevant information from the finance handbook using embeddings and ChromaDB. I also added citation validation to ensure that the AI refers to retrieved finance rules.

[3a]MCP Tools
I developed an MCP tool that allows employees to retrieve their own expense claims. I used trusted employee IDs to ensure that users cannot access other employees' private information.

[3b] AI Agent and Guardrails
I implemented an AI agent using LangGraph that selects and uses appropriate tools based on user queries. I also added guardrails to prevent unauthorized access and limit unnecessary AI calls.

[4]Receipt Processing and Decision-Making
I worked on a system that extracts information from receipt images using Gemini and evaluates expense claims using predefined Python rules. This ensures that financial decisions are based on company policies rather than the AI's judgment.

[5] Manager Approval System
I implemented secure approval and rejection links using HMAC-SHA256. I also used atomic database updates to prevent duplicate or conflicting decisions by managers.

[6]Evaluations and Continuous Integration
I added evaluation scenarios to check normal receipt processing and resistance to prompt injection. I used recorded AI responses and GitHub Actions to automatically test the application after code changes. 

