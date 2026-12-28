"""
Connections to the model and the database. May 2024, restored December 2026.
Replaced: the model, the OpenAI interface, the fixed password. Added: replies must be lists.
"""
from py2neo import Graph
from py2neo import Node, Relationship

import openai
    
from dataclasses import dataclass

import json
from os import environ

def neo4j_uri() -> str:
    return environ.get("NEO4J_URI", "bolt://localhost:7687")

def neo4j_password() -> str:
    password = environ.get("NEO4J_PASSWORD")
    if not password:
        raise RuntimeError("Set NEO4J_PASSWORD in your environment (see README.md).")
    return password

@dataclass
class Assertion:
    name: str
    description: str
    method: callable

    def evaluate(self, prompt: str, response: list[str]) -> bool:
        return self.method(prompt, response)
    
# The shape every reply must have: a list of names and nothing else
LIST_FORMAT = {
    "type": "json_schema",
    "json_schema": {
        "name": "names",
        "strict": True,
        "schema": {
            "type": "object",
            "properties": {"names": {"type": "array", "items": {"type": "string"}}},
            "required": ["names"],
            "additionalProperties": False,
        },
    },
}

@dataclass
class gptConnector:
    model_identifier: str = "gpt-5.6-sol"
    role: str = "user"

    def prompt(self, prompt: str, assertions: list[Assertion]=[]) -> dict:
        """
        Method to send a prompt to the LLM and return its response as a list of names.
        A reply that isn't such a list is reported and treated as an empty list.
        OpenAI errors (missing key, no quota, ...) are raised, so a crawl stops instead of carrying on.
        """
        output = openai.OpenAI().chat.completions.create(
            model=self.model_identifier,
            reasoning_effort="low",
            messages=[{"role": self.role, "content": prompt}],
            response_format=LIST_FORMAT,
        )
        content = output.choices[0].message.content
        try:
            names = json.loads(content)["names"]
            if not isinstance(names, list):
                raise TypeError("names is not a list")
            response = list(dict.fromkeys(name.strip() for name in names if name.strip()))
        except (TypeError, ValueError, KeyError, AttributeError):
            print(f"Ignored a reply that was not a list of names: {content!r}")
            response = []

        assessment = {assertion.name: assertion.evaluate(prompt, response) for assertion in assertions}
        return {"response": response, "assessment": assessment}

@dataclass
class neo4jConnector:
    uri: str #= "bolt://localhost:768
    user: str #= "neo4j"
    password: str

    def __post_init__(self):
        self.graph = Graph(uri=self.uri, auth=(self.user, self.password))

    def create_node(self, label: str, properties: dict) -> Node:
        node = Node(label, **properties)
        self.graph.create(node)
        return node
    
    def create_relationship(self, node1: Node, node2: Node, relationship: str) -> Relationship:
        relationship = Relationship(node1, relationship, node2)
        self.graph.create(relationship)
        return relationship



