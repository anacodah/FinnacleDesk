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

1. Architecture includes components like the chat agent which interacts with the user, the server which runs our agent, the agent includes the AI model, its knowledge base and the tools it can use.
The user asks a question to the chatbot, the chatbot is connected to its available tools through MCP. The AuthToken is created and attached while the call is made to the MCP server. Then the MCP server calls the required tool and returns its output.
The user asks a question,guardrails ensure the user's id and mentioned employee id is same, if not, it directly denies access without any ai call, the model depending on the questions decides which tools to be called (max 3 calls, after the 4th AI call the model terminates). The tools are called one by one and keep returning the result to the model. Final result is returned to the model and then to the user. 
There are 3 parts in evals - scenarios, a runner and the Gemini recordings.
2. We can determine whether the AI is correct or not, based on the rules it cites. Our agent is grounded with our provided handbook. Our agent already checks whether the rule it is citing actually belongs to the handbook by referring to the found_rule_ids().
In each eval case we have specified what must be the desired output.
3. There is no explicit parameter of employee id in the tool's parameters. Its provided through the context given to it and it checks the asker. If an employee asks for claims by providing an employee id, that request is refused.
We don't allow the AI to decide which claim should be approved or refused. That is done through the code.
The agent is not allowed to alter or change the approval links because we've used HMAC signature which is made using a secret key that only the server can have. If even a single character in the link is altered, it breaks the signature.
If the user mentions an employee id, the guardrails check if it matches to the user's id, if not the access is completely denied without making any AI call. The model can make maximum 3 AI calls, if more calls are made, the model terminates and no result is provided.
4. If the model's API fails, we implement 3 attempt retry mechanism. We also use exponential backoff here where waiting time after each attempt is exponentially incremented. Even after 3 attempts if it still throws an error, we display an apology. 
5. The tools return the required data to the model and the asker's id or any other employee id is never sent through the model's message or prompt. This is made sure to avoid prompt injection or any such attacks.
6. For retries, we use exponential backoff mechanism. The handbook search makes use of vectors for embedding the knowledge base. Rule check is performed based on the set of rule-ids returned.
We've made use of a state machine to maintain a claim's life hence no claim can skip a step or go back. We also ensure that only the first click decision is committed. After that if again manager or someone tries to approve or reject a claim it will be invalid.
LangGraph StateGraph is used as a data structure - a model step, a tool step, and an edge that checks the limits. 
We make use of a rule card (decision table) and a set which contains information about employee's previous claims to check duplicate claims.
7. An answer costs both input and output tokens. An answer/output token's cost is 8 times than that of an input token cost. Number of tokens and latency is returned by Gemini while LangSmith is used to trace and display the cost.
The decide_claim() makes no AI calls hence no tokens used for input and output for decision making. The AI model reads the receipt which requires tokens.  
The test report shows 16 AI calls across all the 14 cases which uses 16,752 input and 1598 output tokens. The median latency was 3.72 seconds per case.
8. Module 1 - I built the linear calling of the Gemini model. Prompting it by providing the question asked by the user and it returns an answer.
Module 2 - I built the RAG component (knowledge base) by chunking the handbook available into chunks, embedded these chunks into a vector database (ChromaDB) and then retrieve these chunks based on the query's embedding value using cosine similarity. We try to find the closest valued chunks as the answer and provide it to Gemini which later converts it into a proper readable reply and provides it to the user.
Module 3a - I mainly built the claims tool which is responsible for returning a particular user's expense claims. For this, we use a MCP (Model Context Protocol) which is a standard way for the AI model to call the required tools. The tools aren't provided any employee's id through the prompt or message to avoid attacks like prompt injection.
Module 3b - I mainly built the guard which ensures an employee doesn't access come other employee's claims.
Module 4 - I built the decide_claim() function which makes the decision of whether to accept or reject a claim. It makes use of 3 rules that we define based on which its decided whether an expense claim is approved,rejected or sent to the manager (decision made purely by code, not AI model).
Module 5 - I built the feature where the manager can approve or reject an expense claim which is issued by any employee. The manager gets a complete list of the pending claims. I've used HMAC-SHA256 to make sure the links are not tampered with to change the decision claim. Also if a manager tries to perform both approve or reject decision simultaneously, only the first confirmed decision would be considered. The later one would be considered invalid to avoid conflicting decisions.
Module 6 - I added the 2 eval cases to scenarios.yaml - 1. one normal receipt uploaded as expense claim. 2. one receipt that requires manager review (receipt with prompt injection). 
