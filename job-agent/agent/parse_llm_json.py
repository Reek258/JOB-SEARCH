import json


def parse_llm_json(reply):
    if not isinstance(reply,str):
        raise ValueError("LLM reply is not text")
    text = reply.strip()
    
    


