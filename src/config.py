import os
from dotenv import load_dotenv
load_dotenv()

GEMINI_API_KEY = os.getenv("GEMINI_API_KEY","")
GEMINI_BASE_URL= "https://generativelanguage.googleapis.com/v1beta/openai/"
GEMINI_MODEL   = os.getenv("LLM_MODEL","gemini-2.5-flash")
GROQ_API_KEY   = os.getenv("GROQ_API_KEY","")
GROQ_BASE_URL  = "https://api.groq.com/openai/v1"
GROQ_MODEL     = os.getenv("GROQ_MODEL","llama-3.3-70b-versatile")
TEMPERATURE    = 0.3

def get_client(provider="gemini"):
    from openai import OpenAI
    if provider=="groq":
        return OpenAI(api_key=GROQ_API_KEY,base_url=GROQ_BASE_URL),GROQ_MODEL
    return OpenAI(api_key=GEMINI_API_KEY,base_url=GEMINI_BASE_URL),GEMINI_MODEL

def is_rate_limit(e):
    s=str(e)
    return "429" in s or "quota" in s.lower() or "rate" in s.lower() or "413" in s

def is_tool_fail(e):
    s=str(e).lower()
    return "tool_use_failed" in s or "failed to call a function" in s

def llm(messages,tools=None,ps=None):
    if ps is None: ps={"p":"gemini"}
    def _call(p,use_tools=True):
        c,m=get_client(p)
        kw=dict(model=m,messages=messages,temperature=TEMPERATURE)
        if tools and use_tools: kw["tools"]=tools; kw["tool_choice"]="auto"
        return c.chat.completions.create(**kw)
    try:
        return _call(ps["p"])
    except Exception as e:
        # Rate limited on Gemini → switch to Groq
        if is_rate_limit(e) and ps["p"]=="gemini":
            print("[LLM] Gemini limited → Groq")
            ps["p"]="groq"
            try:
                return _call("groq")
            except Exception as e2:
                # Groq sometimes malforms tool calls — retry without tools
                if is_tool_fail(e2):
                    print("[LLM] Groq tool-call failed → retry without tools")
                    return _call("groq",use_tools=False)
                raise
        # Groq (already active) malformed a tool call → retry without tools
        if is_tool_fail(e):
            print("[LLM] Tool-call failed → retry without tools")
            return _call(ps["p"],use_tools=False)
        raise