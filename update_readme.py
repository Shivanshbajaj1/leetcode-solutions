from collections import Counter
from pathlib import Path
from urllib.parse import quote
import json

ROOT = Path(__file__).resolve().parent
LANGUAGES = {".c": "C", ".cpp": "C++", ".py": "Python"}


def problem_title(slug: str) -> str:
    words = slug.split("-", 1)[1].split("-")
    return " ".join("3Sum" if w == "3sum" else "1D" if w == "1d" else w.capitalize() for w in words)


def build_readme() -> str:
    with (ROOT / "scripts" / "problem_topics.json").open(encoding="utf-8") as file:
        topic_map = json.load(file)
    with (ROOT / "stats.json").open(encoding="utf-8") as file:
        stats = json.load(file)

    difficulty = {
        slug: data.get("difficulty", "not recorded")
        for slug, data in stats.get("leetcode", {}).get("shas", {}).items()
        if isinstance(data, dict)
    }
    problems = []
    languages = Counter()

    for slug, topic in topic_map.items():
        folder = ROOT / topic / slug
        if not folder.is_dir():
            continue
        sources = [p for p in folder.rglob("*") if p.is_file() and p.suffix.lower() in LANGUAGES]
        languages.update(LANGUAGES[p.suffix.lower()] for p in sources)
        problems.append({
            "slug": slug, "id": slug[:4], "title": problem_title(slug),
            "topic": topic, "difficulty": difficulty.get(slug, "not recorded"),
            "languages": sorted({LANGUAGES[p.suffix.lower()] for p in sources},
                                key=lambda x: ["C", "C++", "Python"].index(x)),
            "source_count": len(sources),
        })

    problems.sort(key=lambda p: int(p["id"]))
    topics = Counter(p["topic"] for p in problems)
    levels = Counter(p["difficulty"].lower() for p in problems)
    total_sources = sum(p["source_count"] for p in problems)

    lines = [
        "# LeetCode Solutions", "",
        f"A growing collection of **{len(problems)}** LeetCode problems, organized by their primary interview topic. Each problem has one canonical folder, and alternative implementations in different languages or approaches are kept together.",
        "",
        f"![Problems Solved](https://img.shields.io/badge/Problems-{len(problems)}-success)",
        f"![Easy](https://img.shields.io/badge/Easy-{levels['easy']}-brightgreen)",
        f"![Medium](https://img.shields.io/badge/Medium-{levels['medium']}-orange)",
        f"![Hard](https://img.shields.io/badge/Hard-{levels['hard']}-red)",
        "", "## Progress", "", "| Metric | Count |", "|---|---:|",
        f"| **Unique problems solved** | **{len(problems)}** |",
        f"| Easy | {levels['easy']} |", f"| Medium | {levels['medium']} |",
        f"| Hard | {levels['hard']} |", f"| Solution files | {total_sources} |",
    ]
    lines.extend(f"| {name} implementations | {count} |" for name, count in sorted(languages.items()))
    lines.extend(["", "## Topic-wise organization", "", "| Primary topic | Problems |", "|---|---:|"])
    lines.extend(f"| [{topic}]({quote(topic)}/) | {count} |"
                 for topic, count in sorted(topics.items(), key=lambda x: (-x[1], x[0])))
    lines.extend(["", "## Problem index", "",
                  "| # | Problem | Difficulty | Primary topic | Solutions |",
                  "|---:|---|---|---|---|"])
    for p in problems:
        problem_url = f"https://leetcode.com/problems/{p['slug'].split('-', 1)[1]}/"
        folder_url = f"{quote(p['topic'])}/{p['slug']}/"
        topic_url = f"{quote(p['topic'])}/"
        solution = f"[Open folder]({folder_url}) · {', '.join(p['languages'])}"
        lines.append(f"| {p['id']} | [{p['title']}]({problem_url}) | {p['difficulty'].capitalize()} "
                     f"| [{p['topic']}]({topic_url}) | {solution} |")
    lines.extend([
        "", "## Repository layout", "",
        "Each problem lives inside its primary topic folder, in a folder named with its LeetCode ID and slug. Source files and a problem README (when available) stay together. Multiple approaches and language versions are kept in the same problem folder.",
        "", "Every solved problem appears once in the folder structure.",
        "", "## Updating the repository", "",
        "Add a problem and its primary topic to scripts/problem_topics.json, place its folder under that topic, then run:",
        "", "    python update_readme.py", "",
        "To move root-level or misplaced problem folders into their mapped topic folders, run:",
        "", "    python scripts/organize.py", "", "---", "",
        "*This README is generated from the repository's topic map, solution folders, and difficulty metadata.*", ""
    ])
    return "\n".join(lines)


if __name__ == "__main__":
    (ROOT / "README.md").write_text(build_readme(), encoding="utf-8")
    print("README updated.")
