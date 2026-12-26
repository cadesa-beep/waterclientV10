#!/usr/bin/env python3
"""Downloads performance mods (and what they require) for Minecraft 1.21.11 from Modrinth."""
import json
import os
import urllib.parse
import urllib.request

API = "https://api.modrinth.com/v2"
MODS = ["fabric-api", "sodium", "lithium", "ferrite-core", "immediatelyfast", "entityculling", "dynamic-fps"]
OUT = "performance-mods"


def get(url):
    request = urllib.request.Request(url, headers={"User-Agent": "waterclient-build"})
    with urllib.request.urlopen(request, timeout=60) as response:
        return response.read()


def fetch(project, done):
    if project in done:
        return
    done.add(project)
    query = urllib.parse.urlencode({"loaders": '["fabric"]', "game_versions": '["1.21.11"]'})
    versions = json.loads(get(f"{API}/project/{project}/version?{query}"))
    if not versions:
        print(f"::warning::No 1.21.11 Fabric build for {project}")
        return
    releases = [v for v in versions if v["version_type"] == "release"]
    version = (releases or versions)[0]
    if version["project_id"] in done and project != version["project_id"]:
        return
    done.add(version["project_id"])
    file = next((f for f in version["files"] if f["primary"]), version["files"][0])
    with open(os.path.join(OUT, file["filename"]), "wb") as out:
        out.write(get(file["url"]))
    print("downloaded", file["filename"])
    for dep in version["dependencies"]:
        if dep["dependency_type"] == "required" and dep.get("project_id"):
            fetch(dep["project_id"], done)


os.makedirs(OUT, exist_ok=True)
done = set()
for slug in MODS:
    try:
        # resolve the slug to an id first, so a dependency is never downloaded twice
        fetch(json.loads(get(f"{API}/project/{slug}"))["id"], done)
    except Exception as error:
        print(f"::warning::Could not download {slug}: {error}")
