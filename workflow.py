# workflow.py
# ==================================
# LLM + LangGraph Workflow
# ==================================

import os
from typing import TypedDict
from dotenv import load_dotenv

from langgraph.graph import StateGraph, START, END
from langchain_core.messages import HumanMessage
from langchain_huggingface import HuggingFaceEndpoint, ChatHuggingFace

# ------------------------------
# ENV + LLM SETUP
# ------------------------------

load_dotenv()
HF_TOKEN = os.getenv("HF_TOKEN")


def load_llm():
    endpoint = HuggingFaceEndpoint(
        repo_id="meta-llama/Llama-3.2-3B-Instruct",
        temperature=0.2,
        max_new_tokens=512,
        huggingfacehub_api_token=HF_TOKEN,
        task="text-generation",
    )
    return ChatHuggingFace(llm=endpoint)


llm = load_llm()

# ------------------------------
# STATE
# ------------------------------

class PostState(TypedDict):
    topic: str
    master_post: str
    twitter_post: str
    linkedin_post: str
    whatsapp_post: str
    approved: bool

# ------------------------------
# PROMPTS
# ------------------------------

MASTER_PROMPT = """
Write a neutral master social media post about the topic below.
Make it reusable across platforms.

Topic:
{topic}
"""

TWITTER_PROMPT = """
Rewrite the content below for Twitter.

Rules:
- Max 250 characters
- Concise
- 1–2 hashtags
- Emoji allowed

Content:
{content}
"""

LINKEDIN_PROMPT = """
Rewrite the content below for LinkedIn.

Rules:
- Professional tone
- Short paragraphs
- Add CTA
- 1–3 hashtags

Content:
{content}
"""

WHATSAPP_PROMPT = """
Rewrite the content below for WhatsApp.

Rules:
- Friendly and conversational
- Short
- No hashtags
- Emojis allowed

Content:
{content}
"""

# ------------------------------
# GRAPH NODES
# ------------------------------

def generate_master(state: PostState):
    res = llm.invoke([
        HumanMessage(content=MASTER_PROMPT.format(topic=state["topic"]))
    ])
    return {"master_post": res.content}


def generate_twitter(state: PostState):
    res = llm.invoke([
        HumanMessage(content=TWITTER_PROMPT.format(content=state["master_post"]))
    ])
    return {"twitter_post": res.content}


def generate_linkedin(state: PostState):
    res = llm.invoke([
        HumanMessage(content=LINKEDIN_PROMPT.format(content=state["master_post"]))
    ])
    return {"linkedin_post": res.content}


def generate_whatsapp(state: PostState):
    res = llm.invoke([
        HumanMessage(content=WHATSAPP_PROMPT.format(content=state["master_post"]))
    ])
    return {"whatsapp_post": res.content}


def review_node(state: PostState):
    # Human review happens in UI
    return state

# ------------------------------
# BUILD WORKFLOW
# ------------------------------

def build_workflow():
    graph = StateGraph(PostState)

    graph.add_node("master", generate_master)
    graph.add_node("twitter", generate_twitter)
    graph.add_node("linkedin", generate_linkedin)
    graph.add_node("whatsapp", generate_whatsapp)
    graph.add_node("review", review_node)

    graph.add_edge(START, "master")

    # Parallel edges from master to platforms
    graph.add_edge("master", "twitter")
    graph.add_edge("master", "linkedin")
    graph.add_edge("master", "whatsapp")

    # All platforms lead to review
    graph.add_edge("twitter", "review")
    graph.add_edge("linkedin", "review")
    graph.add_edge("whatsapp", "review")

    graph.add_edge("review", END)

    return graph.compile()
