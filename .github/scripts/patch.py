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
FINAL_REWARD_URL = os.environ.get("FINAL_REWARD_URL", "").strip()

with open("state.json", "r", encoding="utf-8") as f:
    state = json.load(f)

with open("README.md", "r", encoding="utf-8") as f:
    readme = f.read()

def replace_block(text, name, new_content):
    pattern = rf"(<!-- BUG_STATE:{name}_START -->).*?(<!-- BUG_STATE:{name}_END -->)"
    return re.sub(pattern, rf"\1\n{new_content}\n\2", text, flags=re.DOTALL)

def log_solver(text, solver, stage_label, timestamp):
    row = f"| @{solver} | {stage_label} | {timestamp} |"
    if "*No one yet" in text:
        header = "| Solver | Stage Patched | Timestamp (UTC) |\n| :--- | :--- | :--- |\n"
        return replace_block(text, "SOLVERS", header + row)
    return text.replace("<!-- BUG_STATE:SOLVERS_END -->", f"{row}\n<!-- BUG_STATE:SOLVERS_END -->")

changed = "false"
close_issue = "true"
reply = ""
lower_title = title.lower()

# --- STAGE 0 -> 1: STACK LOGO ---
if lower_title == "fix 1/3: stack-logo":
    if state["stage"] >= 1:
        reply = f"Hey @{author}! Bug 1/3 is already patched. Check the profile README for **Bug 2/3**!"
    else:
        state["stage"] = 1
        state["last_solver"] = author
        state["updated_at"] = now

        readme = replace_block(readme, "STACK", '<img src="./assets/stack-fixed.svg" alt="Docker (Patched)" />')
        readme = replace_block(readme, "STATUS", f"""<blockquote>
  <b>✅ Nice going, @{author}!</b> You patched the Docker logo.
</blockquote>""")
        readme = replace_block(readme, "QUOTE_HINT", """<sub>
  ⚠️ Bug 2/3: Decode the text, then
  <a href="https://github.com/Fred-CodeCrafts/Fred-CodeCrafts/issues/new?title=FIX+2%2F3%3A+%5BDECODED_TEXT_HERE%5D&body=Decoded+text%3A+%5BPASTE+YOUR+DECODED+TEXT+HERE%5D">submit Fix 2/3 here</a>.
</sub>""")
        readme = log_solver(readme, author, "Bug 1/3 (`stack-logo`)", now)

        changed = "true"
        reply = (
            f"Nice going, @{author}! 🎉 You patched **Bug 1/3** (`Docker` logo restored).\n\n"
            f"### 🔍 Next up: Bug 2/3\n"
            f"Refresh my profile — the stack logo is fixed, **but my intro quote is still scrambled**.\n"
            f"Inspect my **sidebar Organizations** and `https://github.com/Fred-CodeCrafts.keys` to find the author, then open **Fix 2/3**!"
        )

# --- STAGE 1 -> 2: INTRO QUOTE ---
elif lower_title.startswith("fix 2/3:"):
    # Hey, I see you trying to skip ahead. Finish Bug 1 first!
    if state["stage"] < 1:
        reply = f"Hold up @{author}! You need to fix **Bug 1/3** (`stack-logo`) before patching Bug 2/3."
    elif state["stage"] >= 2:
        reply = f"Hey @{author}! Bug 2/3 is already patched — check the profile README for **Bug 3/3**!"
    elif not STAGE2_ANSWER:
        raise RuntimeError("STAGE2_ANSWER must be configured to validate Bug 2 submissions.")
    elif lower_title.split("fix 2/3:", 1)[1].strip() == STAGE2_ANSWER:
        state["stage"] = 2
        state["last_solver"] = author
        state["updated_at"] = now

        readme = replace_block(
            readme,
            "QUOTE",
            '<i>"He loves her too early / She loved him too late."</i>',
        )
        readme = replace_block(readme, "QUOTE_HINT", "")
        readme = replace_block(readme, "STATUS", f"""<blockquote>
  <b>✅ Quote decoded by @{author}!</b><br />
  <b>⚠️ Bug 3/3 Detected:</b> One last glitch — the 3D core on the right is still drifting off-axis.<br />
  <i>Hint: Click the spinning donut to visit my site and find the calibration token, then <a href="https://github.com/Fred-CodeCrafts/Fred-CodeCrafts/issues/new?title=FIX+3%2F3%3A+%5BCALIBRATION_TOKEN%5D&body=Core+calibrated!">submit Fix 3/3 here</a>.</i>
</blockquote>""")
        readme = log_solver(readme, author, "Bug 2/3 (`intro-quote`)", now)

        changed = "true"
        reply = (
            f"Spot on, @{author}! 🙌 The quote is decoded and Bug 2/3 is patched.\n\n"
            f"### 🔍 Final Boss: Bug 3/3\n"
            f"The **3D core** on the right is still drifting off-axis. Click the spinning donut, "
            f"find the calibration token on my site, then open **Fix 3/3**!"
        )
    else:
        reply = (
            f"That decoded text doesn't look right, @{author}. "
            f"Please double-check it and open a new Bug 2/3 issue with your answer in the title."
        )

# --- STAGE 2 -> 3: 3D CORE CALIBRATION ---
elif lower_title.startswith("fix 3/3:"):
    submitted = lower_title.split("fix 3/3:", 1)[1].strip()
    # I know what you're doing—no jumping to the final boss before Bug 2!
    if state["stage"] < 2:
        reply = f"Whoa @{author} — fix **Bug {state['stage'] + 1}/3** first before jumping to Bug 3/3!"
    elif state["stage"] >= 3:
        reply = f"The page is already 100% restored, @{author}! Stay tuned for the next reset."
    # Still guessing? You'll need to find the actual calibration token.
    elif STAGE3_ANSWER and submitted == STAGE3_ANSWER:
        state["stage"] = 3
        state["last_solver"] = author
        state["updated_at"] = now

        readme = replace_block(readme, "DONUT", """<a href="https://github.com/Fred-CodeCrafts/Fred-CodeCrafts/blob/main/assets/donut-calibrated.gif?plain=1">
  <img src="./assets/donut-calibrated.gif" width="100%" alt="Calibrated spinning ASCII donut" />
</a>
<br />
<sub><code>CORE_AXIS: LOCKED // 100% OPERATIONAL</code></sub>""")
        readme = replace_block(readme, "STATUS", f"""<blockquote>
  <b>👑 Page 100% Restored by @{author}!</b><br />
  All systems nominal. Thanks for fixing my profile — you've earned a spot in the Repair Crew below.
</blockquote>""")
        readme = log_solver(readme, author, "Bug 3/3 (`core-calibration` 🏆)", now)

        changed = "true"
        reply = (
            f"🏆 **GG, @{author}!** You fixed all 3 bugs and restored my entire profile!\n\n"
            f"Your handle has been permanently logged in the **Page Repair Crew** table on my README.\n\n"
            f"### 🎁 Your Reward\n"
            f"Here is your secret stash link: {FINAL_REWARD_URL}"
        )
    else:
        reply = f"Calibration failed, @{author}! Double-check the token on my site or in my web console."

else:
    reply = (
        f"Hey @{author}! To start the repair, open an issue titled "
        f"`FIX 1/3: stack-logo` using the broken badge link in the README."
    )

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