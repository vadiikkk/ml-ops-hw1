import os
import subprocess
from pathlib import Path

def setup_clearml_config():
    clearml_config_dir = Path.home() / ".clearml"
    clearml_config_dir.mkdir(exist_ok=True)
    
    config_file = clearml_config_dir / "clearml.conf"
    
    api_host = os.getenv("CLEARML_API_HOST", "http://clearml-service:8080")
    web_host = os.getenv("CLEARML_WEB_HOST", "http://clearml-service:8008")
    
    config_content = f"""api {{
    # ClearML Server API
    api_server {api_host}
    web_server {web_host}
    
    # Credentials (will be set via environment or default)
    credentials {{
        "access_key" = ""
        "secret_key" = ""
    }}
    
    # Storage
    storage {{
        cache {{
            default_base_dir = "/tmp/clearml_cache"
        }}
    }}
    
    # Logging
    sdk {{
        log {{
            task {{
                output_uri = ""
            }}
        }}
    }}
}}
"""
    
    with open(config_file, 'w') as f:
        f.write(config_content)
    
    print(f"ClearML config created at {config_file}")
    print(f"API Server: {api_host}")
    print(f"Web Server: {web_host}")

if __name__ == '__main__':
    setup_clearml_config()
