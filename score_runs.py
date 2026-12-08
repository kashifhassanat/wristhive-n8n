"""Score the saved n8n captions with the same shop checklist as the Python app."""
import csv
import json
import re
from pathlib import Path

HERE = Path(__file__).resolve().parent
PLATFORMS = ("linkedin", "x", "instagram")

# Expected concepts are set from the inputs, independently of the writer.
CONCEPTS = [
    ("ring", "birthday"), ("chocolate", "Eid"), ("bracelet", "friend"),
    ("ring", "anniversary"), ("chocolate", "thank"), ("bracelet", "birthday"),
    ("box", "friend"), ("basket", "baby"), ("plate", "booklet"), ("ring", "bracelet"),
]
LIMITS = {"linkedin": 700, "x": 279, "instagram": 450}

def checklist(platform, text, concepts, banned):
    prose=re.sub(r"(?:\s+#\w+)+\s*$","",text).strip()
    sentences=[s for s in re.split(r"[?!.]+",prose) if s.strip()]
    topic=all(re.search(term,prose,re.I) for term in concepts)
    plain=bool(sentences) and all(len(s.split())<=20 for s in sentences)
    style={"linkedin":len(re.split(r"\n\s*\n",text.strip()))==2,
           "x":"\n" not in text and not re.search(r"https?://|#\w",text),
           "instagram":bool(re.search(r"(?:\s+#\w+){2,3}$",text)) and 2<=len(re.findall(r"#\w+",text))<=3}
    invitation = re.search(
        r"\b(?:message us|DM (?:us|to)|visit (?:us|our|the|Wrist)|order (?:by|via|from|yours|now)|"
        r"shop (?:our|the|at|with)|browse (?:our|the)|stop by|drop by|come (?:by|in)|"
        r"contact us|send us|see us|place (?:your|an) order)\b", prose.replace("Wrist.Hive", "Wrist"), re.I)
    return {"tone":bool(topic and plain and style[platform] and not re.search(r"[?؟]", prose)),
            "length":0<len(text)<=LIMITS[platform],
            "no_banned_phrase":not any(term in text.casefold() for term in banned),
            "call_to_action":bool(invitation)}


def main():
    runs = json.loads((HERE / "evaluation/runs.json").read_text(encoding="utf-8"))
    ideas = json.loads((HERE / "ideas.json").read_text(encoding="utf-8"))
    if [run["idea"] for run in runs] != ideas or len(ideas) != len(CONCEPTS):
        raise ValueError("The saved runs must match the ten evaluation ideas in order.")
    voice = (HERE / "prompts/voice.md").read_text(encoding="utf-8")
    banned = next(line.split(": ", 1)[1].split(" | ") for line in voice.splitlines()
                  if line.startswith("Avoid these phrases:"))
    rows = []
    for run, concepts in zip(runs, CONCEPTS):
        for platform in PLATFORMS:
            caption = run["pack"][platform]
            checks = checklist(platform, caption, concepts, banned)
            rows.append({"idea_id": run["id"], "platform": platform, "characters": len(caption),
                         **checks, "pass": all(checks.values())})
    with (HERE / "evaluation/scores.csv").open("w", newline="", encoding="utf-8") as output:
        writer = csv.DictWriter(output, fieldnames=rows[0])
        writer.writeheader()
        writer.writerows(rows)
    passed = sum(row["pass"] for row in rows)
    print(f"{passed}/{len(rows)} drafts passed ({passed / len(rows):.0%}).")


if __name__ == "__main__":
    main()
