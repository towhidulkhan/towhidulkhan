# Odoo Docker Setup with VS Code Debugging

This guide walks you through setting up Odoo in a Docker container on Windows, connecting with VS Code, installing addons, and configuring debugging.

## Prerequisites

- Docker Desktop for Windows installed and running
- Visual Studio Code installed
- VS Code extensions: Remote - Containers, Python

## Step 1: Create Docker Compose Configuration

Create a new directory for your Odoo project (e.g., `C:\odoo-project`) and create a `docker-compose.yml` file:

```yaml
version: '3.8'

services:
  web:
    image: odoo:17.0
    container_name: odoo_web
    depends_on:
      - db
    ports:
      - "8069:8069"
      - "5678:5678"  # Debug port
    volumes:
      - odoo-web-data:/var/lib/odoo
      - ./config:/etc/odoo
      - ./addons:/mnt/extra-addons
    environment:
      - HOST=db
      - USER=odoo
      - PASSWORD=odoo
    command: --dev=all

  db:
    image: postgres:15
    container_name: odoo_db
    ports:
      - "5432:5432"
    environment:
      - POSTGRES_DB=postgres
      - POSTGRES_PASSWORD=odoo
      - POSTGRES_USER=odoo
      - PGDATA=/var/lib/postgresql/data/pgdata
    volumes:
      - odoo-db-data:/var/lib/postgresql/data/pgdata

volumes:
  odoo-web-data:
  odoo-db-data:
```

## Step 2: Create Odoo Configuration

Create a `config` folder and an `odoo.conf` file inside it:

```ini
[options]
addons_path = /mnt/extra-addons,/usr/lib/python3/dist-packages/odoo/addons
admin_passwd = admin
db_host = db
db_port = 5432
db_user = odoo
db_password = odoo
limit_time_cpu = 600
limit_time_real = 1200
dev_mode = reload,xml
```

## Step 3: Create Addon Directory Structure

Create an `addons` folder for your custom modules. Here's a sample addon structure:

```
addons/
└── my_custom_module/
    ├── __init__.py
    ├── __manifest__.py
    ├── models/
    │   ├── __init__.py
    │   └── my_model.py
    ├── views/
    │   └── my_views.xml
    └── security/
        └── ir.model.access.csv
```

### Sample Module Files

**addons/my_custom_module/__init__.py:**
```python
from . import models
```

**addons/my_custom_module/__manifest__.py:**
```python
{
    'name': 'My Custom Module',
    'version': '17.0.1.0.0',
    'category': 'Tools',
    'summary': 'A sample custom module',
    'description': """
        This is a sample custom module for demonstration
    """,
    'author': 'Your Name',
    'website': 'https://www.yourwebsite.com',
    'depends': ['base'],
    'data': [
        'security/ir.model.access.csv',
        'views/my_views.xml',
    ],
    'installable': True,
    'application': False,
    'auto_install': False,
}
```

**addons/my_custom_module/models/__init__.py:**
```python
from . import my_model
```

**addons/my_custom_module/models/my_model.py:**
```python
from odoo import models, fields, api

class MyCustomModel(models.Model):
    _name = 'my.custom.model'
    _description = 'My Custom Model'

    name = fields.Char(string='Name', required=True)
    description = fields.Text(string='Description')
    active = fields.Boolean(string='Active', default=True)
    
    @api.model
    def create(self, vals):
        # Add breakpoint here for debugging
        result = super(MyCustomModel, self).create(vals)
        return result
```

## Step 4: Start the Containers

Open PowerShell or Command Prompt in your project directory and run:

```bash
docker-compose up -d
```

Wait for the containers to start, then access Odoo at `http://localhost:8069`

## Step 5: Configure VS Code for Remote Development

### Install Required VS Code Extensions:
1. Remote - Containers (ms-vscode-remote.remote-containers)
2. Python (ms-python.python)
3. Odoo (jigar-patel.odoosnippets) - Optional but helpful

### Create `.devcontainer` Configuration

Create a `.devcontainer` folder in your project root with a `devcontainer.json` file:

```json
{
    "name": "Odoo Development",
    "dockerComposeFile": "../docker-compose.yml",
    "service": "web",
    "workspaceFolder": "/mnt/extra-addons",
    "customizations": {
        "vscode": {
            "extensions": [
                "ms-python.python",
                "ms-python.debugpy",
                "jigar-patel.odoosnippets"
            ],
            "settings": {
                "python.defaultInterpreterPath": "/usr/bin/python3",
                "python.linting.enabled": true,
                "python.linting.pylintEnabled": true
            }
        }
    },
    "forwardPorts": [8069, 5678],
    "postCreateCommand": "pip install debugpy"
}
```

### Connect to the Container

1. Open VS Code
2. Press `F1` or `Ctrl+Shift+P`
3. Type "Remote-Containers: Attach to Running Container"
4. Select the `odoo_web` container
5. Open the folder `/mnt/extra-addons`

## Step 6: Configure Debugging

### Method 1: Using debugpy (Recommended)

Create a `.vscode/launch.json` file in your workspace:

```json
{
    "version": "0.2.0",
    "configurations": [
        {
            "name": "Odoo: Attach to Container",
            "type": "python",
            "request": "attach",
            "connect": {
                "host": "localhost",
                "port": 5678
            },
            "pathMappings": [
                {
                    "localRoot": "${workspaceFolder}",
                    "remoteRoot": "/mnt/extra-addons"
                }
            ],
            "justMyCode": false
        }
    ]
}
```

### Modify docker-compose.yml to enable debugging:

Update the `web` service command to:

```yaml
command: >
  bash -c "pip install debugpy &&
           python -m debugpy --listen 0.0.0.0:5678 /usr/bin/odoo --dev=all"
```

Restart the container:
```bash
docker-compose down
docker-compose up -d
```

### Method 2: Using pdb (Alternative)

For quick debugging, you can use Python's built-in debugger:

```python
# In your Python code
import pdb; pdb.set_trace()
```

Then attach to the container's shell:
```bash
docker exec -it odoo_web bash
```

## Step 7: Install Your Custom Addon

1. Access Odoo at `http://localhost:8069`
2. Create a new database or use an existing one
3. Go to Apps menu
4. Click "Update Apps List" (you may need to activate developer mode first)
5. Search for your module name (e.g., "My Custom Module")
6. Click Install

### Enable Developer Mode:
- Go to Settings
- At the bottom right, click "Activate the developer mode"
- Or add `?debug=1` to the URL

## Step 8: Debug Your Code

1. Set breakpoints in your Python code in VS Code
2. Start the debugger in VS Code (F5 or Debug > Start Debugging)
3. Perform actions in Odoo that trigger your code
4. The debugger will pause at your breakpoints

### Debugging Tips:

- Use `self.env.cr.commit()` carefully when debugging
- Check the Odoo logs: `docker-compose logs -f web`
- Restart Odoo after code changes: `docker-compose restart web`
- Use `--dev=all` flag for auto-reload on Python file changes

## Step 9: Common Commands

```bash
# View logs
docker-compose logs -f web

# Restart Odoo
docker-compose restart web

# Stop containers
docker-compose down

# Start containers
docker-compose up -d

# Access container shell
docker exec -it odoo_web bash

# Update module
# In container:
odoo -u my_custom_module -d your_database_name --stop-after-init

# Install module via CLI
odoo -i my_custom_module -d your_database_name --stop-after-init
```

## Troubleshooting

### Module not appearing:
- Ensure the addon path is correct in `odoo.conf`
- Restart the Odoo container
- Update the apps list in Odoo UI

### Debugger not connecting:
- Check if port 5678 is exposed in docker-compose.yml
- Verify debugpy is installed in the container
- Ensure the container is running with the debug command

### Permission issues on Windows:
- Run Docker Desktop as Administrator
- Check folder permissions in Windows
- Consider using WSL2 for better compatibility

### Database connection issues:
- Ensure the PostgreSQL container is running
- Check database credentials in odoo.conf
- Wait a moment for PostgreSQL to fully start before Odoo connects

## Additional Resources

- Official Odoo Documentation: https://www.odoo.com/documentation/17.0/
- Odoo GitHub Repository: https://github.com/odoo/odoo
- Docker Hub Odoo: https://hub.docker.com/_/odoo

## Project Structure Overview

```
odoo-project/
├── docker-compose.yml
├── config/
│   └── odoo.conf
├── addons/
│   └── my_custom_module/
│       ├── __init__.py
│       ├── __manifest__.py
│       ├── models/
│       ├── views/
│       └── security/
└── .devcontainer/
    └── devcontainer.json
```

Good luck with your Odoo development!
