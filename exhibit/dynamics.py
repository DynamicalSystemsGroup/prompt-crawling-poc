"""
The local update rules. May 2024, restored December 2026.
update_game_attributes, _platforms and _influences were run in 2024. crawl_and_update was written
then but could not run: it and update_game_record were rebuilt in 2026 to do what they were written to do.
"""
#for each game in the database use gpt to get a list of its attributes and platforms and create the corresponding nodes and relationships in the graph database.
import re

from connectors import gptConnector, neo4jConnector, neo4j_password, neo4j_uri

# Initialize connectors
gpt_conn = gptConnector()
neo4j_conn = neo4jConnector(uri=neo4j_uri(), user="neo4j", password=neo4j_password())

# Fetch games from the Neo4j database
games_query = "MATCH (g:Game) RETURN g.id AS id, g.name AS name"
games = neo4j_conn.graph.run(games_query).data()

def make_game_id(game_name):
    # Same style as the seed data: "Elden Ring" -> "game:elden_ring"
    return "game:" + re.sub(r"[\W_]+", "_", game_name.lower()).strip("_")

def spelling_key(name):
    # "Single-player", "Single Player" and "single player" are one name
    return re.sub(r"[\W_]+", "", name.lower())

# Platforms with more than one everyday name
SAME_PLATFORM = {
    "pc": ["Personal Computer"],
    "windows": ["Personal Computer"],
    "windowspc": ["Personal Computer"],
    "microsoftwindows": ["Personal Computer"],
    "msdos": ["DOS"],
    "necpc98": ["PC-98"],
    "necpc9801": ["PC-98"],
    "xboxseriesxs": ["Xbox Series X", "Xbox Series S"],
}

def use_known_names(label, names):
    """
    Swap each name for the spelling already in the graph, if there is one. The first spelling wins.
    """
    known = {spelling_key(row["name"]): row["name"] for row in neo4j_conn.graph.run(f"MATCH (n:{label}) RETURN n.name AS name").data()}
    return list(dict.fromkeys(known.setdefault(spelling_key(name), name) for name in names if spelling_key(name)))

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
    prompt = f"The current gameplay attributes for the game {game_name}, which refer to aspects of the game experienced by players, are: {current_attributes_list}. Please list the updated attributes as a list of attribute names."
    response_data = gpt_conn.prompt(prompt)
    new_attributes = use_known_names("Attribute", response_data['response'])
    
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
        neo4j_conn.graph.run(relationship_query, game_id=game_id, attr_name=attr_name)
        print(f"Relationship between Game '{game_id}' and Attribute '{attr_name}' is in place.")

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
    prompt = f"The current platforms for the game {game_name} are: {current_platforms_list}. Please list the updated platforms as a list of platform names."
    response_data = gpt_conn.prompt(prompt)
    new_platforms = [name for reply in response_data['response'] for name in SAME_PLATFORM.get(spelling_key(reply), [reply])]
    new_platforms = use_known_names("Platform", new_platforms)
    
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
        neo4j_conn.graph.run(relationship_query, game_id=game_id, plat_name=plat_name)
        print(f"Relationship between Game '{game_id}' and Platform '{plat_name}' is in place.")

def update_game_influences(game_id):
    # Fetch the game node
    game_query = "MATCH (g:Game {id: $game_id}) RETURN g"
    game_node = neo4j_conn.graph.run(game_query, game_id=game_id).data()
    
    if not game_node:
        print(f"No game found with ID: {game_id}")
        return
    
    # Use GPT to ask for influences related to the game
    game_name = game_node[0]['g']['name']
    prompt = f"Considering the network of games based on their attributes and development history, which games likely influenced the creation of {game_name}? Please consider if the developers of the influencing games were involved in {game_name}, or if the influencing games predate {game_name} and share key attributes such as gameplay mechanics, themes, or narrative elements. Give only video games, by their full official titles, most influential first."
    response_data = gpt_conn.prompt(prompt)
    influenced_games = response_data['response']
    
    # Process each influenced game
    for rank, influenced_game_name in enumerate(influenced_games):
        influenced_game_id = make_game_id(influenced_game_name)
        if influenced_game_id in ("game:", game_id):
            continue  # not a usable title, or the game itself
        
        # Create the game if it doesn't exist. The id is what lets the crawl visit it later
        influenced_game_query = "MATCH (g:Game {id: $influenced_game_id}) RETURN g"
        influenced_game_node = neo4j_conn.graph.run(influenced_game_query, influenced_game_id=influenced_game_id).data()
        if not influenced_game_node:
            new_game_properties = {"id": influenced_game_id, "name": influenced_game_name}
            neo4j_conn.create_node("Game", new_game_properties)
            print(f"Game '{influenced_game_name}' added to the database.")
        
        # Create relationship if it doesn't exist. rank 0 is the most influential
        relationship_query = """
        MATCH (g:Game {id: $game_id}), (ig:Game {id: $influenced_game_id})
        MERGE (g)-[r:INFLUENCED_BY]->(ig)
        SET r.rank = $rank
        """
        neo4j_conn.graph.run(relationship_query, game_id=game_id, influenced_game_id=influenced_game_id, rank=rank)
        print(f"Relationship 'INFLUENCED_BY' between '{game_name}' and '{influenced_game_name}' is in place.")

def update_game_record(game_id):
    update_game_attributes(game_id)
    update_game_platforms(game_id)
    update_game_influences(game_id)

def crawl_and_update(game_id, hops=3, max_influences=3):
    """
    Update a game, then the games that influenced it, and so on, up to `hops` steps away.
    Each game is updated once, with 3 model calls, and at most `max_influences` influences are
    followed from each. The defaults allow up to 1 + 3 + 9 + 27 = 40 games, or 120 model calls.
    """
    visited = {game_id}
    current = [game_id]
    for hop in range(hops + 1):
        upcoming = []
        for current_id in current:
            print(f"--- hop {hop}: updating {current_id}")
            update_game_record(current_id)
            
            # Fetch 1-hop neighbor games, most influential first
            neighbor_query = """
            MATCH (g:Game {id: $game_id})-[r:INFLUENCED_BY]->(ng:Game)
            RETURN ng.id AS neighbor_id ORDER BY r.rank, ng.id LIMIT $max_influences
            """
            neighbors = neo4j_conn.graph.run(neighbor_query, game_id=current_id, max_influences=max_influences).data()
            for neighbor in neighbors:
                if neighbor['neighbor_id'] not in visited:
                    visited.add(neighbor['neighbor_id'])
                    upcoming.append(neighbor['neighbor_id'])
        current = upcoming

def one_ring_further(max_games=40):
    """
    New in 2026. Update the games at the edge of the graph: named as an influence, but never asked about.
    The most often named go first. The default allows up to 40 games, or 120 model calls.
    """
    edge_query = """
    MATCH (g:Game)<-[r:INFLUENCED_BY]-(:Game) WHERE NOT (g)-[:INFLUENCED_BY]->()
    RETURN g.id AS id, count(r) AS named_by ORDER BY named_by DESC, id LIMIT $max_games
    """
    for game in neo4j_conn.graph.run(edge_query, max_games=max_games).data():
        print(f"--- edge: updating {game['id']}")
        update_game_record(game['id'])
