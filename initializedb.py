from neo4j import GraphDatabase

uri = "bolt://localhost:7687"  # Update this URI if you're connecting to a remote instance or cloud service
username = "neo4j"
password = "12345678"

driver = GraphDatabase.driver(uri, auth=(username, password))

def create_graph(tx):
    # Create Games
    tx.run("CREATE (a:Game {id: 'game:elden_ring', name: 'Elden Ring', "
           "description: 'An action role-playing game set in a dark fantasy universe created by Hidetaka Miyazaki and George R.R. Martin.', "
           "release_date: '2022-02-25T00:00:00Z'})")
    
    # Create Attributes
    attributes = [
        {"id": "attribute:open_world", "name": "Open World", "description": "A game with a large, explorable environment."},
        {"id": "attribute:challenging_combat", "name": "Challenging Combat", "description": "A game with difficult and demanding combat encounters."},
        # Add more attributes here
    ]
    for attribute in attributes:
        tx.run("CREATE (:Attribute {id: $id, name: $name, description: $description})", 
               id=attribute["id"], name=attribute["name"], description=attribute["description"])
    
    # Create Platforms
    platforms = [
        {"id": "platform:ps4", "name": "PlayStation 4"},
        {"id": "platform:ps5", "name": "PlayStation 5"},
        # Add more platforms here
    ]
    for platform in platforms:
        tx.run("CREATE (:Platform {id: $id, name: $name})", id=platform["id"], name=platform["name"])
    
    # Create Relationships
    tx.run("MATCH (a:Game {id: 'game:elden_ring'}), "
           "(b:Attribute {id: 'attribute:open_world'}) "
           "CREATE (a)-[:HAS_ATTRIBUTE]->(b)")
    # Repeat for other relationships

with driver.session() as session:
    session.write_transaction(create_graph)

driver.close()
