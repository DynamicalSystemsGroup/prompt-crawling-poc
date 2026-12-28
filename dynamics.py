#for each game in the database use gpt to get a list of its attributes and platforms and create the corresponding nodes and relationships in the graph database.
from connectors import gptConnector, neo4jConnector, neo4j_password

# Initialize connectors
gpt_conn = gptConnector()
neo4j_conn = neo4jConnector(uri="bolt://localhost:7687", user="neo4j", password=neo4j_password())

# Fetch games from the Neo4j database
games_query = "MATCH (g:Game) RETURN g.id AS id, g.name AS name"
games = neo4j_conn.graph.run(games_query).data()

def ensure_platform_exists(platform_name):
    # Check if the platform already exists in the database
    platform_query = "MATCH (p:Platform {name: $platform_name}) RETURN p"
    existing_platform = neo4j_conn.graph.run(platform_query, platform_name=platform_name).data()
    
    # If the platform does not exist, create it
    if not existing_platform:
        platform_properties = {"name": platform_name}
        new_platform_node = neo4j_conn.create_node("Platform", platform_properties)
        print(f"Platform '{platform_name}' added to the database.")
    else:
        print(f"Platform '{platform_name}' already exists in the database.")

# Example usage:
# ensure_platform_exists("Xbox Series X")

def ensure_attribute_exists(attribute_name):
    # Check if the attribute already exists in the database
    attribute_query = "MATCH (a:Attribute {name: $attribute_name}) RETURN a"
    existing_attribute = neo4j_conn.graph.run(attribute_query, attribute_name=attribute_name).data()
    
    # If the attribute does not exist, create it
    if not existing_attribute:
        attribute_properties = {"name": attribute_name}
        new_attribute_node = neo4j_conn.create_node("Attribute", attribute_properties)
        print(f"Attribute '{attribute_name}' added to the database.")
    else:
        print(f"Attribute '{attribute_name}' already exists in the database.")

def update_game_attributes(game_id):
    # Fetch the game node
    game_query = "MATCH (g:Game {id: $game_id}) RETURN g"
    game_node = neo4j_conn.graph.run(game_query, game_id=game_id).data()
    
    if not game_node:
        print(f"No game found with ID: {game_id}")
        return
    
    # Use GPT to ask for attributes related to the game
    game_name = game_node[0]['g']['name']  # Assuming the name is stored under 'name'
    current_attributes_query = "MATCH (g:Game {name: $game_name})-[:HAS_ATTRIBUTE]->(a:Attribute) RETURN a.name AS name"
    current_attributes_result = neo4j_conn.graph.run(current_attributes_query, game_name=game_name).data()
    current_attributes_list = ', '.join([attr['name'] for attr in current_attributes_result])
    prompt = f"The current gameplay attributes for the game {game_name}, which refer to aspects of the game experienced by players, are: {current_attributes_list}. Please list the updated attributes formatted as comma-separated attribute names."
    response_data = gpt_conn.prompt(prompt)
    response = response_data['response']
    # Strip preamble and extract only the list of attributes
    attribute_list_start = response.find(':') + 1  # Find the colon and start extracting after it
    attribute_list = response[attribute_list_start:]
    new_attributes = [attr.strip() for attr in attribute_list.split(',')]
    
    # Update attributes
    for attr_name in new_attributes:
        # Ensure the attribute exists in the database
        ensure_attribute_exists(attr_name)
        
        # Create relationship if it doesn't exist
        relationship_query = """
        MATCH (g:Game {id: $game_id}), (a:Attribute {name: $attr_name})
        MERGE (g)-[r:HAS_ATTRIBUTE]->(a)
        RETURN r
        """
        relationship = neo4j_conn.graph.run(relationship_query, game_id=game_id, attr_name=attr_name).data()
        
        if not relationship:
            print(f"Relationship between Game '{game_id}' and Attribute '{attr_name}' created.")
        else:
            print(f"Relationship between Game '{game_id}' and Attribute '{attr_name}' already exists.")

# Example usage:
# update_game_attributes("game:elden_ring")

def update_game_platforms(game_id):
    # Fetch the game node
    game_query = "MATCH (g:Game {id: $game_id}) RETURN g"
    game_node = neo4j_conn.graph.run(game_query, game_id=game_id).data()
    
    if not game_node:
        print(f"No game found with ID: {game_id}")
        return
    
    # Use GPT to ask for platforms related to the game
    game_name = game_node[0]['g']['name']  # Assuming the name is stored under 'name'
    current_platforms_query = "MATCH (g:Game {name: $game_name})-[:AVAILABLE_ON]->(p:Platform) RETURN p.name AS name"
    current_platforms_result = neo4j_conn.graph.run(current_platforms_query, game_name=game_name).data()
    current_platforms_list = ', '.join([plat['name'] for plat in current_platforms_result])
    prompt = f"The current platforms for the game {game_name} are: {current_platforms_list}. Please list the updated platforms formatted as comma-separated platform names."
    response_data = gpt_conn.prompt(prompt)
    response = response_data['response']
    new_platforms = response.split(', ')  # Assuming the response is a comma-separated list of platforms
    
    # Update platforms
    for plat_name in new_platforms:
        # Ensure the platform exists in the database
        platform_query = "MATCH (p:Platform {name: $plat_name}) RETURN p"
        platform_node = neo4j_conn.graph.run(platform_query, plat_name=plat_name).data()
        if not platform_node:
            platform_properties = {"name": plat_name}
            new_platform_node = neo4j_conn.create_node("Platform", platform_properties)
            print(f"Platform '{plat_name}' added to the database.")
        else:
            print(f"Platform '{plat_name}' already exists in the database.")
        
        # Create relationship if it doesn't exist
        relationship_query = """
        MATCH (g:Game {id: $game_id}), (p:Platform {name: $plat_name})
        MERGE (g)-[r:AVAILABLE_ON]->(p)
        RETURN r
        """
        relationship = neo4j_conn.graph.run(relationship_query, game_id=game_id, plat_name=plat_name).data()
        
        if not relationship:
            print(f"Relationship between Game '{game_id}' and Platform '{plat_name}' created.")
        else:
            print(f"Relationship between Game '{game_id}' and Platform '{plat_name}' already exists.")

def update_game_influences(game_id):
    # Fetch the game node
    game_query = "MATCH (g:Game {id: $game_id}) RETURN g"
    game_node = neo4j_conn.graph.run(game_query, game_id=game_id).data()
    
    if not game_node:
        print(f"No game found with ID: {game_id}")
        return
    
    # Use GPT to ask for influences related to the game
    game_name = game_node[0]['g']['name']
    prompt = f"Considering the network of games based on their attributes and development history, which games likely influenced the creation of {game_name}? Please consider if the developers of the influencing games were involved in {game_name}, or if the influencing games predate {game_name} and share key attributes such as gameplay mechanics, themes, or narrative elements."
    response_data = gpt_conn.prompt(prompt)
    influenced_games = response_data['response'].split(', ')
    
    # Process each influenced game
    for influenced_game_name in influenced_games:
        # Check if the influenced game exists in the database
        influenced_game_query = "MATCH (g:Game {name: $influenced_game_name}) RETURN g"
        influenced_game_node = neo4j_conn.graph.run(influenced_game_query, influenced_game_name=influenced_game_name).data()
        
        if not influenced_game_node:
            # Verify if the influenced game name is actually a game before creating a node
            is_game_prompt = f"Is '{influenced_game_name}' a game?"
            is_game_response = gpt_conn.prompt(is_game_prompt)
            if 'yes' in is_game_response['response'].lower():
                # Create new game node
                new_game_properties = {"name": influenced_game_name}
                new_game_node = neo4j_conn.create_node("Game", new_game_properties)
                print(f"Game '{influenced_game_name}' added to the database.")
            else:
                print(f"'{influenced_game_name}' is not identified as a game. Node creation skipped.")
                continue
        else:
            new_game_node = influenced_game_node[0]
        
        # Create relationship if it doesn't exist
        relationship_query = """
        MATCH (g:Game {id: $game_id}), (ig:Game {name: $influenced_game_name})
        MERGE (g)-[r:INFLUENCED_BY]->(ig)
        RETURN r
        """
        relationship = neo4j_conn.graph.run(relationship_query, game_id=game_id, influenced_game_name=influenced_game_name).data()
        
        if not relationship:
            print(f"Relationship 'INFLUENCED_BY' between '{game_name}' and '{influenced_game_name}' created.")
        else:
            print(f"Relationship 'INFLUENCED_BY' between '{game_name}' and '{influenced_game_name}' already exists.")

def update_game_record(game_id):
    # Fetch the game node
    game_query = f"MATCH (g:Game {{id: '{game_id}'}}) RETURN g"
    game_node = neo4j_conn.graph.run(game_query).data()
    
    if not game_node:
        print(f"No game found with ID: {game_id}")
        return
    
    game_name = game_node[0]['g']['name']
    
    # Update platform information
    platform_query = f"MATCH (g:Game {{id: '{game_id}'}})-[r:AVAILABLE_ON]->(p:Platform) RETURN p"
    existing_platforms = neo4j_conn.graph.run(platform_query).data()
    existing_platform_names = {platform['p']['name'] for platform in existing_platforms}
    
    # Assuming a method to fetch platform data
    platform_data = fetch_platform_data(game_name)  # This method needs to be defined or assumed to be available
    for platform in platform_data:
        if platform['name'] not in existing_platform_names:
            new_platform_node = neo4j_conn.create_node("Platform", platform)
            neo4j_conn.create_relationship(game_id, new_platform_node, "AVAILABLE_ON")
            print(f"Platform '{platform['name']}' linked to Game '{game_id}'.")
        else:
            print(f"Platform '{platform['name']}' already linked to Game '{game_id}'.")

    # Update attribute information
    attribute_query = f"MATCH (g:Game {{id: '{game_id}'}})-[r:HAS_ATTRIBUTE]->(a:Attribute) RETURN a"
    existing_attributes = neo4j_conn.graph.run(attribute_query).data()
    existing_attribute_names = {attribute['a']['name'] for attribute in existing_attributes}
    
    # Assuming a method to fetch attribute data
    attribute_data = fetch_attribute_data(game_name)  # This method needs to be defined or assumed to be available
    for attribute in attribute_data:
        if attribute['name'] not in existing_attribute_names:
            new_attribute_node = neo4j_conn.create_node("Attribute", attribute)
            neo4j_conn.create_relationship(game_id, new_attribute_node, "HAS_ATTRIBUTE")
            print(f"Attribute '{attribute['name']}' linked to Game '{game_id}'.")
        else:
            print(f"Attribute '{attribute['name']}' already linked to Game '{game_id}'.")

    # Update influence relationships
    influence_query = f"MATCH (g:Game {{id: '{game_id}'}})-[r:INFLUENCED_BY]->(ig:Game) RETURN ig"
    existing_influences = neo4j_conn.graph.run(influence_query).data()
    existing_influence_names = {influence['ig']['name'] for influence in existing_influences}
    
    # Use GPT to ask for influences related to the game
    prompt = f"Which games influenced the creation of {game_name}?"
    response_data = gpt_conn.prompt(prompt)
    influenced_games = response_data['response'].split(', ')
    
    for influence_name in influenced_games:
        if influence_name not in existing_influence_names:
            new_influence_node = neo4j_conn.create_node("Game", {"name": influence_name})
            neo4j_conn.create_relationship(game_id, new_influence_node, "INFLUENCED_BY")
            print(f"Game '{game_id}' influenced by '{influence_name}' added.")
        else:
            print(f"Game '{game_id}' already influenced by '{influence_name}'.")


def fetch_attribute_data(game_name):
    # Fetch existing attributes from the graph
    attribute_query = f"MATCH (g:Game {{name: '{game_name}'}})-[:HAS_ATTRIBUTE]->(a:Attribute) RETURN a"
    existing_attributes = neo4j_conn.graph.run(attribute_query).data()
    existing_attribute_descriptions = [attr['a']['description'] for attr in existing_attributes]
    
    # Create a prompt for GPT to generate new attributes based on existing ones
    prompt = f"Given the attributes {existing_attribute_descriptions}, suggest new attributes for the game {game_name}."
    response_data = gpt_conn.prompt(prompt)
    
    # Parse the response to extract new attributes
    new_attributes = response_data['response'].split(', ')
    attribute_data = [{'name': attr.strip()} for attr in new_attributes if attr.strip() not in existing_attribute_descriptions]
    
    return attribute_data

def fetch_platform_data(game_name):
    # Fetch existing platforms from the graph
    platform_query = f"MATCH (g:Game {{name: '{game_name}'}})-[:AVAILABLE_ON]->(p:Platform) RETURN p"
    existing_platforms = neo4j_conn.graph.run(platform_query).data()
    existing_platform_names = [platform['p']['name'] for platform in existing_platforms]
    
    # Create a prompt for GPT to generate new platforms based on existing ones
    prompt = f"Given the platforms {existing_platform_names}, suggest new platforms for the game {game_name}."
    response_data = gpt_conn.prompt(prompt)
    
    # Parse the response to extract new platforms
    new_platforms = response_data['response'].split(', ')
    platform_data = [{'name': platform.strip()} for platform in new_platforms if platform.strip() not in existing_platform_names]
    
    return platform_data


def crawl_and_update(game_id, hops=3):
        if hops < 0:
            return
        # Update the current game record
        update_game_record(game_id)
        
        # Fetch 1-hop neighbor games
        neighbor_query = f"MATCH (g:Game {{id: '{game_id}'}})-[:INFLUENCED_BY]->(ng:Game) RETURN ng.id as neighbor_id"
        neighbors = neo4j_conn.graph.run(neighbor_query).data()
        
        # Recursively update each neighbor
        for neighbor in neighbors:
            crawl_and_update(neighbor['neighbor_id'], hops - 1)  
