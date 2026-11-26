#!/usr/bin/env python3
"""Lay out generated Maven artifacts as a static Maven repository.

The Navix jcefmaven fork publishes its small artifacts (wrapper, API jar, poms,
sources, javadoc) to a `maven` branch of the fork, which is served by
raw.githubusercontent.com. Large native bundles stay on GitHub Releases.

Usage: publish_static_repo.py <artifact_dir> <repo_root>
"""

import hashlib
import os
import shutil
import sys
import xml.etree.ElementTree as ET

NS = "{http://maven.apache.org/POM/4.0.0}"


def read_coordinates(pom_path):
    tree = ET.parse(pom_path)
    root = tree.getroot()
    group_id = root.findtext(NS + "groupId")
    artifact_id = root.findtext(NS + "artifactId")
    version = root.findtext(NS + "version")
    if not (group_id and artifact_id and version):
        raise ValueError("incomplete coordinates in " + pom_path)
    return group_id, artifact_id, version


def checksums(path):
    data = open(path, "rb").read()
    for algo, name in ((hashlib.md5, ".md5"), (hashlib.sha1, ".sha1"), (hashlib.sha256, ".sha256")):
        with open(path + name, "w", encoding="ascii") as f:
            f.write(algo(data).hexdigest())


def main():
    if len(sys.argv) != 3:
        print(__doc__)
        return 1
    artifact_dir, repo_root = sys.argv[1], sys.argv[2]

    published = 0
    for name in sorted(os.listdir(artifact_dir)):
        if not name.endswith(".pom"):
            continue
        pom = os.path.join(artifact_dir, name)
        group_id, artifact_id, version = read_coordinates(pom)
        base = name[: -len(".pom")]
        target = os.path.join(repo_root, *group_id.split("."), artifact_id, version)
        os.makedirs(target, exist_ok=True)

        copied = []
        for suffix in ("", "-sources", "-javadoc"):
            jar = os.path.join(artifact_dir, base + suffix + ".jar")
            if os.path.exists(jar):
                dest = os.path.join(target, os.path.basename(jar))
                shutil.copy2(jar, dest)
                copied.append(dest)
        dest_pom = os.path.join(target, name)
        shutil.copy2(pom, dest_pom)
        copied.append(dest_pom)

        for f in copied:
            checksums(f)
        published += 1
        print(f"{group_id}:{artifact_id}:{version} -> {len(copied)} files")

    print(f"Published {published} artifact(s) into {repo_root}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
