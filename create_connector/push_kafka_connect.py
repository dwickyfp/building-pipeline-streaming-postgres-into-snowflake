import json
import requests
import sys
from typing import Dict, Any

def load_config(config_file: str) -> Dict[str, Any]:
    """
    Load connector configuration from a JSON file.
    
    Args:
        config_file (str): Path to the configuration JSON file
        
    Returns:
        Dict[str, Any]: Loaded configuration
    """
    try:
        with open(config_file, 'r') as f:
            return json.load(f)
    except FileNotFoundError:
        print(f"Error: Configuration file {config_file} not found")
        sys.exit(1)
    except json.JSONDecodeError:
        print(f"Error: Invalid JSON in configuration file {config_file}")
        sys.exit(1)

def create_connector(kafka_connect_url: str, config: Dict[str, Any]) -> None:
    """
    Create a new connector in Kafka Connect.
    
    Args:
        kafka_connect_url (str): URL of the Kafka Connect REST API
        config (Dict[str, Any]): Connector configuration
    """
    # Ensure the URL ends with /connectors
    if not kafka_connect_url.endswith('/connectors'):
        kafka_connect_url = f"{kafka_connect_url.rstrip('/')}/connectors"
    
    headers = {
        'Content-Type': 'application/json',
        'Accept': 'application/json'
    }
    
    try:
        # Make the POST request to create the connector
        response = requests.post(
            kafka_connect_url,
            headers=headers,
            json=config
        )
        
        # Check if the request was successful
        response.raise_for_status()
        
        print("Connector created successfully!")
        print("Response:", json.dumps(response.json(), indent=2))
        
    except requests.exceptions.RequestException as e:
        print(f"Error creating connector: {str(e)}")
        if hasattr(e.response, 'text'):
            print(f"Response: {e.response.text}")
        sys.exit(1)

def main():
    # Default Kafka Connect REST API URL
    kafka_connect_url = "http://localhost:8083"
    
    # Load configuration from config.json
    config = load_config('config.json')
    
    # Create the connector
    create_connector(kafka_connect_url, config)

if __name__ == "__main__":
    main()
