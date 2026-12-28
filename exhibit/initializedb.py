"""
The seed: Elden Ring, seven attributes, seven platforms. May 2024, data unchanged.
"""
from neo4j import GraphDatabase

from connectors import neo4j_password, neo4j_uri

uri = neo4j_uri()  # Set NEO4J_URI if you're connecting to a remote instance or cloud service
username = "neo4j"
password = neo4j_password()

def create_graph(tx):
    # Create Games
    tx.run("CREATE (a:Game {id: 'game:elden_ring', name: 'Elden Ring', "
           "description: 'An action role-playing game set in a dark fantasy universe created by Hidetaka Miyazaki and George R.R. Martin.', "
           "release_date: '2022-02-25T00:00:00Z'})")
    
    # Create Attributes
    attributes = [
        {"id": "attribute:open_world", "name": "Open World", "description": "A game with a large, explorable environment."},
        {"id": "attribute:challenging_combat", "name": "Challenging Combat", "description": "A game with difficult and demanding combat encounters."},
        {"id": "attribute:role_playing_game", "name": "Role Playing Game", "description": "A game where players assume the roles of characters in a fictional setting."},
        {"id": "attribute:single_player", "name": "Single Player", "description": "A game designed to be played by one person."},
        {"id": "attribute:limited_co_op", "name": "Limited Co-op", "description": "A game that offers limited cooperative gameplay features."},
        {"id": "attribute:visually_stunning", "name": "Visually Stunning", "description": "A game that offers breathtaking visuals."},
        {"id": "attribute:dark_fantasy", "name": "Dark Fantasy", "description": "A game that features dark, often gloomy and grim settings."},
    ]
    for attribute in attributes:
        tx.run("CREATE (:Attribute {id: $id, name: $name, description: $description})", 
               id=attribute["id"], name=attribute["name"], description=attribute["description"])
    
    # Create Platforms
    platforms = [
        {"id": "platform:ps4", "name": "PlayStation 4"},
        {"id": "platform:ps5", "name": "PlayStation 5"},
        {"id": "platform:steam_os", "name": "Steam OS"},
        {"id": "platform:xbox_one", "name": "Xbox One"},
        {"id": "platform:xbox_s", "name": "Xbox Series S"},
        {"id": "platform:xbox_x", "name": "Xbox Series X"},
        {"id": "platform:pc", "name": "Personal Computer"},
    ]
    for platform in platforms:
        tx.run("CREATE (:Platform {id: $id, name: $name})", id=platform["id"], name=platform["name"])
    
    # Create Relationships between Game and Attributes
    attribute_ids = [
        'attribute:open_world', 'attribute:challenging_combat', 'attribute:role_playing_game',
        'attribute:single_player', 'attribute:limited_co_op', 'attribute:visually_stunning',
        'attribute:dark_fantasy'
    ]
    for attribute_id in attribute_ids:
        tx.run("MATCH (g:Game {id: 'game:elden_ring'}), (a:Attribute {id: $attribute_id}) "
               "CREATE (g)-[:HAS_ATTRIBUTE]->(a)", attribute_id=attribute_id)

    # Create Relationships between Game and Platforms
    platform_ids = [
        'platform:ps4', 'platform:ps5', 'platform:steam_os', 'platform:xbox_one',
        'platform:xbox_s', 'platform:xbox_x', 'platform:pc'
    ]
    for platform_id in platform_ids:
        tx.run("MATCH (g:Game {id: 'game:elden_ring'}), (p:Platform {id: $platform_id}) "
               "CREATE (g)-[:AVAILABLE_ON]->(p)", platform_id=platform_id)


def initialize():
    with GraphDatabase.driver(uri, auth=(username, password)) as driver, driver.session() as session:
        session.execute_write(lambda tx: tx.run("MATCH (n) DETACH DELETE n").consume())  # This line wipes the database
        session.execute_write(create_graph)

if __name__ == "__main__":
    initialize()
