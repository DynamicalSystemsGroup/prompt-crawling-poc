from py2neo import Graph
from py2neo import Node, Relationship

import openai
    
from dataclasses import dataclass, field

#import requests
from os import environ
#import re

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

    def evaluate(self, prompt: str, response: str) -> bool:
        return self.method(prompt, response)
    
@dataclass
class gptConnector:
    model_identifier: str = "gpt-4-1106-preview"
    role: str = "user"
    # Use default_factory for the mutable default value
    auth: dict = field(default_factory=lambda: {"Authorization": f"Bearer {environ.get('OPENAI_API_KEY')}"})

    def prompt(self, prompt: str, assertions: list[Assertion]=[]) -> str:
        """
        Method to send a prompt to the LLM and return its response using the openai package.
        """
        try:
            output = openai.ChatCompletion.create(
                model=self.model_identifier,
                messages=[{"role": self.role, "content": prompt}]
            )
            
            response=output['choices'][0]['message']['content']
            assessment = {assertion.name: assertion.evaluate(prompt, response) for assertion in assertions}

            # Extract the content from the response
            return {"response":response, "assessment": assessment}
        
        except openai.error.OpenAIError as e:
            # Handle any OpenAI related errors
            return f"An error occurred: {e}"
        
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



