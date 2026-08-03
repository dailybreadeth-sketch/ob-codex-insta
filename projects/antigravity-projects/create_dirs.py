import datetime
today = datetime.datetime.now().strftime("%Y-%m-%d")
project_md = f"""---
id: antigravity-projects
type: project
status: active
active_skills: []
default_search_scope: "project"
updated: {today}
validation: passed
---
# Antigravity Projects
"""
with open('/Users/hejjoon/Workspace/osdn_codex/projects/antigravity-projects/PROJECT.md', 'w') as f:
    f.write(project_md)

config_toml = """
"""
with open('/Users/hejjoon/Workspace/osdn_codex/projects/antigravity-projects/.codex/config.toml', 'w') as f:
    f.write(config_toml)
print("Updated")
