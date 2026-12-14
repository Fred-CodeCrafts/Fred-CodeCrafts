import json
import os
import re
from datetime import datetime, timedelta, timezone


def replace_block(text, name, new_content):
    pattern = re.compile(
        rf"(<!-- BUG_STATE:{name}_START -->).*?(<!-- BUG_STATE:{name}_END -->)",
        re.DOTALL,
    )
    updated, count = pattern.subn(
        lambda match: f"{match.group(1)}\n{new_content}\n{match.group(2)}",
        text,
    )
    if count != 1:
        raise ValueError(f"Expected one {name} block, found {count}.")
    return updated


def reset_expired_state(state, readme, now):
    if state["stage"] == 0:
        return state, readme, False

    updated_at = datetime.strptime(
        state["updated_at"], "%Y-%m-%d %H:%M UTC"
    ).replace(tzinfo=timezone.utc)
    if now - updated_at < timedelta(hours=24):
        return state, readme, False

    readme = replace_block(
        readme,
        "QUOTE",
        """<h3>
  <i>"⠨⠶⠠⠓⠑ ⠇⠕⠧⠑⠎ ⠓⠑⠗ ⠞⠕⠕ ⠑⠁⠗⠇⠽ ⠌ ⠠⠎⠓⠑ ⠇⠕⠧⠑⠙ ⠓⠊⠍ ⠞⠕⠕ ⠇⠁⠞⠑⠲⠨⠄"</i>
</h3>""",
    )
    readme = replace_block(
        readme,
        "STACK",
        """<a href="https://github.com/Fred-CodeCrafts/Fred-CodeCrafts/issues/new?title=FIX+1%2F3%3A+stack-logo&body=Hey+bro%2C+patching+that+broken+stack+logo+for+you%21+%28this+is+a+simple+patch%2C+just+create+an+issue%29">
  <img src="./assets/stack-broken.svg" alt="ERR_404: Broken Stack Logo" />
</a>""",
    )
    readme = replace_block(readme, "STATUS_STACK", """<blockquote>
  <b>⚠️ Bug 1/3 detected:</b><br />
  Click the broken badge above (or <a href="https://github.com/Fred-CodeCrafts/Fred-CodeCrafts/issues/new?title=FIX+1%2F3%3A+stack-logo&body=Hey+bro%2C+patching+that+broken+stack+logo+for+you%21+%28this+is+a+simple+patch%2C+just+create+an+issue%29">open an issue here</a>).
</blockquote>""")
    readme = replace_block(readme, "STATUS_QUOTE", "")
    readme = replace_block(
        readme,
        "DONUT",
        """<a href="https://fred-codecrafts.github.io">
  <img src="./assets/donut-glitched.gif" width="100%" alt="Off-axis spinning ASCII donut" />
</a>
<br />
<sub><code>CORE_AXIS: DRIFTING // ERR_0x03</code></sub>
        <!-- BUG_STATE:STATUS_DONUT_START -->

        <!-- BUG_STATE:STATUS_DONUT_END -->
        <!-- BUG_STATE:DONUT_HINT_START -->

        <!-- BUG_STATE:DONUT_HINT_END -->
<br />
<img src="./assets/parrot-live.gif" width="100%" alt="Recolored parrot.live terminal animation" />
<br />
<sub>Parrot frames from <a href="https://github.com/hugomd/parrot.live">parrot.live</a>, based on <a href="https://github.com/jmhobbs/terminal-parrot">terminal-parrot</a> (MIT).</sub>""",
    )
    readme = replace_block(readme, "QUOTE_HINT", "")
    readme = replace_block(readme, "STATUS_DONUT", "")
    readme = replace_block(readme, "DONUT_HINT", "")
    readme = replace_block(readme, "COMPLETION", "")

    state["stage"] = 0
    state["last_solver"] = None
    state["updated_at"] = None
    return state, readme, True


def main():
    with open("state.json", "r", encoding="utf-8") as file:
        state = json.load(file)
    with open("README.md", "r", encoding="utf-8") as file:
        readme = file.read()

    state, readme, changed = reset_expired_state(
        state, readme, datetime.now(timezone.utc)
    )
    if changed:
        with open("state.json", "w", encoding="utf-8") as file:
            json.dump(state, file, indent=2)
            file.write("\n")
        with open("README.md", "w", encoding="utf-8") as file:
            file.write(readme)

    output_path = os.environ.get("GITHUB_OUTPUT")
    if not output_path:
        raise RuntimeError("GITHUB_OUTPUT is required to report the reset result.")
    with open(output_path, "a", encoding="utf-8") as output:
        output.write(f"changed={str(changed).lower()}\n")


if __name__ == "__main__":
    main()
