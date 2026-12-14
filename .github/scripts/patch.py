import json
import os
import re
from datetime import datetime, timezone
from uuid import uuid4

title = os.environ.get("ISSUE_TITLE", "").strip()
author = os.environ.get("ISSUE_AUTHOR", "visitor").strip()
now = datetime.now(timezone.utc).strftime("%Y-%m-%d %H:%M UTC")

# Secrets injected securely from GitHub Actions
STAGE2_ANSWER = os.environ.get("STAGE2_ANSWER", "").strip().lower()
STAGE3_ANSWER = os.environ.get("STAGE3_ANSWER", "").strip().lower()

with open("state.json", "r", encoding="utf-8") as f:
    state = json.load(f)

with open("README.md", "r", encoding="utf-8") as f:
    readme = f.read()

def replace_block(text, name, new_content):
    pattern = rf"(<!-- BUG_STATE:{name}_START -->).*?(<!-- BUG_STATE:{name}_END -->)"
    replacement = rf"\1\n{new_content}\n\2" if new_content else r"\1\n\2"
    return re.sub(pattern, replacement, text, flags=re.DOTALL)

def log_solver(text, solver, stage_label, timestamp):
    row = f"<tr><td>@{solver}</td><td>{stage_label}</td><td>{timestamp}</td></tr>"
    row_counts = {}
    for side in ("LEFT", "RIGHT"):
        pattern = rf"<!-- BUG_STATE:SOLVERS_{side}_START -->(.*?)<!-- BUG_STATE:SOLVERS_{side}_END -->"
        match = re.search(pattern, text, flags=re.DOTALL)
        if match is None:
            raise RuntimeError(f"Missing SOLVERS_{side} block in README.md.")
        row_counts[side] = len(re.findall(r"<tr><td>", match.group(1)))

    completed_cycles = sum(row_counts.values()) // 3
    side = "LEFT" if completed_cycles % 2 == 0 else "RIGHT"
    marker = f"<!-- BUG_STATE:SOLVERS_{side}_END -->"
    if marker not in text:
        raise RuntimeError(f"Missing {marker} marker in README.md.")
    return text.replace(marker, f"{row}\n{marker}", 1)

def strip_answer_brackets(value):
    value = value.strip()
    if value.startswith("[") and value.endswith("]"):
        return value[1:-1].strip()
    return value

changed = "false"
close_issue = "true"
reply = ""
lower_title = title.lower()
normalized_title = strip_answer_brackets(lower_title)

# --- STAGE 0 -> 1: STACK LOGO ---
if normalized_title == "fix 1/3: stack-logo":
    if state["stage"] >= 1:
        reply = f"Hey @{author}! Bug 1/3 is already patched. Check the profile README for **Bug 2/3**!"
    else:
        state["stage"] = 1
        state["last_solver"] = author
        state["updated_at"] = now

        readme = replace_block(readme, "STACK", '<img src="./assets/stack-fixed.svg" alt="Docker (Patched)" />')
        readme = replace_block(
            readme,
            "STATUS_STACK",
            f"<blockquote><h4>✅ Bug 1/3 patched by @{author}!</h4></blockquote>",
        )
        readme = replace_block(
            readme,
            "STATUS_QUOTE",
            """<br />
<sub>⚠️ Bug 2/3 detected — decode the quote. <a href="https://github.com/Fred-CodeCrafts/Fred-CodeCrafts/issues/new?title=FIX+2%2F3%3A+%5BDECODED_TEXT_HERE%5D&body=Decoded+text%3A+%5BPASTE+YOUR+DECODED+TEXT+HERE%5D">submit Fix 2/3 here</a>.</sub>""",
        )
        readme = replace_block(readme, "STATUS_DONUT", "")
        readme = replace_block(readme, "QUOTE_HINT", "")
        readme = replace_block(readme, "DONUT_HINT", "")
        readme = log_solver(readme, author, "Bug 1/3 (`stack-logo`)", now)

        changed = "true"
        reply = (
            f"Nice going, @{author}! 🎉 **Bug 1/3** is patched automatically when you submit the issue; no code changes were needed.\n\n"
            f"### 🔍 Next up: Bug 2/3\n"
            f"Refresh my profile — the stack logo is fixed, **but my intro quote is still scrambled**.\n"
            f"Inspect my **sidebar Organizations** and `https://github.com/Fred-CodeCrafts.keys` to find the author, decode the quote, then submit an issue with the answer in brackets. No code changes are needed."
        )

# --- STAGE 1 -> 2: INTRO QUOTE ---
elif normalized_title.startswith("fix 2/3:"):
    # Hey, I see you trying to skip ahead. Finish Bug 1 first!
    if state["stage"] < 1:
        reply = f"Hold up @{author}! You need to fix **Bug 1/3** (`stack-logo`) before patching Bug 2/3."
    elif state["stage"] >= 2:
        reply = f"Hey @{author}! Bug 2/3 is already patched — check the profile README for **Bug 3/3**!"
    elif not STAGE2_ANSWER:
        raise RuntimeError("STAGE2_ANSWER must be configured to validate Bug 2 submissions.")
    elif strip_answer_brackets(normalized_title.split("fix 2/3:", 1)[1]) == STAGE2_ANSWER:
        state["stage"] = 2
        state["last_solver"] = author
        state["updated_at"] = now

        readme = replace_block(
            readme,
            "STACK",
            '<img src="./assets/stack-fixed.svg" alt="Docker (Patched)" />',
        )
        readme = replace_block(readme, "STATUS_STACK", "<br />")
        readme = replace_block(
            readme,
            "QUOTE",
            '<i>"He loves her too early / She loved him too late."</i>',
        )
        readme = replace_block(readme, "QUOTE_HINT", "")
        readme = replace_block(
            readme,
            "STATUS_QUOTE",
            f"<br />\n<sub>✅ Bug 2/3 patched by @{author}!</sub>",
        )
        readme = replace_block(
            readme,
            "STATUS_DONUT",
            "<br />\n<sub>⚠️ Bug 3/3 detected — the donut needs repair.</sub>",
        )
        readme = replace_block(
            readme,
            "DONUT_HINT",
            """<br />
<sub>
  <a href="https://github.com/Fred-CodeCrafts/Fred-CodeCrafts/issues/new?title=FIX+3%2F3%3A+%5Bx%3Ay%3Az%3Aw%5D&body=Answer+format%3A+%5Bx%3Ay%3Az%3Aw%5D.">Submit an issue.</a>
</sub>""",
        )
        readme = log_solver(readme, author, "Bug 2/3 (`intro-quote`)", now)

        changed = "true"
        reply = (
            f"Spot on, @{author}! 🙌 The quote is decoded and Bug 2/3 is patched.\n\n"
            f"### 🔍 Final Boss: Bug 3/3\n"
            f"Submit an issue titled `FIX 3/3: [x:y:z:w]` using the answer's four-part format."
        )
    else:
        reply = (
            f"That decoded text doesn't look right, @{author}. "
            f"Please double-check it and open a new Bug 2/3 issue with your answer in the title."
        )

# --- STAGE 2 -> 3: SOURCE HOLES ---
elif normalized_title.startswith("fix 3/3:"):
    submitted = strip_answer_brackets(normalized_title.split("fix 3/3:", 1)[1])
    if state["stage"] < 2:
        reply = f"Whoa @{author} — fix **Bug {state['stage'] + 1}/3** first before jumping to Bug 3/3!"
    elif state["stage"] >= 3:
        reply = f"The page is already 100% restored, @{author}! Stay tuned for the next reset."
    elif not STAGE3_ANSWER:
        raise RuntimeError("STAGE3_ANSWER must be configured to validate Bug 3 submissions.")
    elif submitted == STAGE3_ANSWER:
        state["stage"] = 3
        state["last_solver"] = author
        state["updated_at"] = now

        readme = replace_block(
            readme,
            "STACK",
            '<img src="./assets/stack-fixed.svg" alt="Docker (Patched)" />',
        )
        readme = replace_block(
            readme,
            "QUOTE",
            '<i>"He loves her too early / She loved him too late."</i>',
        )
        readme = replace_block(readme, "STATUS_STACK", "")
        readme = replace_block(readme, "STATUS_QUOTE", "")
        readme = replace_block(readme, "DONUT", """<a href="https://github.com/Fred-CodeCrafts/Fred-CodeCrafts/blob/main/assets/donut-calibrated.gif?plain=1">
  <img src="./assets/donut-calibrated.gif" width="100%" alt="Sprinkled fixed ASCII donut" />
</a>
<br />
<sub><code>🎉 BUG HUNT COMPLETE // 3/3 FOUND</code></sub>
<!-- BUG_STATE:STATUS_DONUT_START -->

<!-- BUG_STATE:STATUS_DONUT_END -->
<!-- BUG_STATE:DONUT_HINT_START -->

<!-- BUG_STATE:DONUT_HINT_END -->
""")
        readme = replace_block(readme, "STATUS_DONUT", "")
        readme = replace_block(readme, "DONUT_HINT", "")
        readme = replace_block(
            readme,
            "COMPLETION",
            f"""<div align="center">
<blockquote>
  <b>🎉 All 3 bugs found by @{author}!</b><br />
  You inspected the source instead of stopping at the surface. Great job! I hope you had fun.
</blockquote>
</div>""",
        )
        readme = log_solver(readme, author, "Bug 3/3 (`source-holes` 🏆)", now)

        changed = "true"
        reply = (
            f"🔎 You inspected the source instead of stopping at the surface. Great job, @{author}! "
            f"You found all the bugs — I hope you had fun. Thanks for playing!"
        )
    else:
        reply = (
            f"Hey @{author}! Use the four-part answer format `[x:y:z:w]` in the Bug 3/3 issue title."
        )

else:
    if state["stage"] == 0:
        reply = (
            f"Hey @{author}! To start Bug 1/3, just submit an issue titled "
            f"`[FIX 1/3: stack-logo]`. No code changes are needed; the workflow handles the patch."
        )
    elif state["stage"] == 1:
        reply = (
            f"Hey @{author}! For Bug 2/3, decode the quote and submit an issue with the answer in brackets. "
            f"No code changes are needed."
        )
    elif state["stage"] == 2:
        reply = (
            f"Hey @{author}! For Bug 3/3, use the four-part answer format `[x:y:z:w]` in the issue title."
        )
    else:
        reply = f"Hey @{author}! The page is already fully restored."

if changed == "true":
    with open("README.md", "w", encoding="utf-8") as f:
        f.write(readme)
    with open("state.json", "w", encoding="utf-8") as f:
        json.dump(state, f, indent=2)
        f.write("\n")

output_path = os.environ.get("GITHUB_OUTPUT")
if not output_path:
    raise RuntimeError("GITHUB_OUTPUT is required to return the issue workflow result.")

delimiter = f"PATCH_REPLY_{uuid4().hex}"
while delimiter in reply:
    delimiter = f"PATCH_REPLY_{uuid4().hex}"

with open(output_path, "a", encoding="utf-8") as output:
    output.write(f"changed={changed}\n")
    output.write(f"new_stage={state['stage']}\n")
    output.write(f"close_issue={close_issue}\n")
    output.write(f"reply<<{delimiter}\n{reply}\n{delimiter}\n")