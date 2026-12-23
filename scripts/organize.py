from pathlib import Path
import filecmp
import json
import re
import subprocess

ROOT = Path(__file__).resolve().parent.parent
with (ROOT / "scripts" / "problem_topics.json").open(encoding="utf-8") as file:
    TOPICS = json.load(file)
PROBLEM = re.compile(r"^\d{4}-")


def git_move(source: Path, target: Path) -> None:
    target.parent.mkdir(parents=True, exist_ok=True)
    subprocess.run(
        ["git", "mv", "--", str(source.relative_to(ROOT)), str(target.relative_to(ROOT))],
        cwd=ROOT, check=True
    )


def merge_folder(source: Path, target: Path) -> None:
    target.mkdir(parents=True, exist_ok=True)
    for item in sorted(source.iterdir()):
        destination = target / item.name
        if item.is_dir():
            if destination.exists():
                merge_folder(item, destination)
            else:
                git_move(item, destination)
        elif destination.exists():
            if item.is_file() and destination.is_file() and filecmp.cmp(item, destination, shallow=False):
                subprocess.run(["git", "rm", "--", str(item.relative_to(ROOT))], cwd=ROOT, check=True)
            else:
                raise FileExistsError(f"Refusing to overwrite different files: {item} -> {destination}")
        else:
            git_move(item, destination)
    source.rmdir()


def organize() -> None:
    topic_names = set(TOPICS.values())

    # Correct folders that are currently inside the wrong topic directory.
    for topic_dir in list(ROOT.iterdir()):
        if not topic_dir.is_dir() or topic_dir.name not in topic_names:
            continue
        for problem_dir in list(topic_dir.iterdir()):
            if not problem_dir.is_dir() or not PROBLEM.match(problem_dir.name):
                continue
            expected = TOPICS.get(problem_dir.name)
            if expected and expected != topic_dir.name:
                destination = ROOT / expected / problem_dir.name
                print(f"Moving {problem_dir.relative_to(ROOT)} -> {destination.relative_to(ROOT)}")
                merge_folder(problem_dir, destination)

    # Move or merge folders still at the repository root.
    for problem_dir in list(ROOT.iterdir()):
        if not problem_dir.is_dir() or not PROBLEM.match(problem_dir.name):
            continue
        topic = TOPICS.get(problem_dir.name)
        if not topic:
            print(f"Skipping unmapped problem: {problem_dir.name}")
            continue
        destination = ROOT / topic / problem_dir.name
        print(f"Organizing {problem_dir.name} -> {topic}/")
        if destination.exists():
            merge_folder(problem_dir, destination)
        else:
            git_move(problem_dir, destination)

    print("Organization complete.")


if __name__ == "__main__":
    organize()
