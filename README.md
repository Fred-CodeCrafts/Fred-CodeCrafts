<!-- =========================================================
     LAYER 0: RAW SOURCE HOOK
     Only visible to people who click "Raw" or inspect the file.
     ========================================================= -->
<!--
  [LOG_00]: You checked the source. Good instinct.
  Next: Look closely at the light/dark banner, or check my .keys endpoint.
  Cipher key for Layer 2: ⠨⠵⠨⠁ ⠨⠺⠨⠁⠨⠗⠨⠥⠨⠙⠨⠕
-->

<!-- =========================================================
     1. HEADER & DUAL-THEME BANNER
     Swap dark-banner.svg and light-banner.svg in your repo.
     Hide a faint clue or coordinate inside light-banner.svg!
     ========================================================= -->
<div align="center">
  <picture>
    <source media="(prefers-color-scheme: dark)" srcset="./assets/banner-dark.svg" />
    <source media="(prefers-color-scheme: light)" srcset="./assets/banner-light.svg" />
    <img alt="Header Banner" src="./assets/banner-dark.svg" width="100%" />
  </picture>

  <h3>Your Name — Builder & Systems Tinkerer</h3>
  <p>
    Exploring backend architecture, security, and weird edge cases.
    <!-- Zero-width characters can also be hidden right inside normal text above -->
  </p>
</div>

---

<!-- =========================================================
     2. TWO-COLUMN CORE: BIO + VISUAL ANCHOR
     Clean surface info on the left, live status/art on the right.
     ========================================================= -->
<table>
  <tr>
    <td width="58%" valign="top">
      <h4>Currently</h4>
      <ul>
        <li>Building distributed tools & automated workflows</li>
        <li>Breaking things in CTFs and hardening systems</li>
        <li>Signal lost at <code>0x1F4A</code> — <a href="https://github.com/YOUR_USERNAME/YOUR_USERNAME/commit/SHORT_HASH">last known trace</a></li>
      </ul>

      <h4>Stack</h4>
      <p>
        <img src="https://img.shields.io/badge/Go-00ADD8?style=flat-square&logo=go&logoColor=white" />
        <img src="https://img.shields.io/badge/Python-3776AB?style=flat-square&logo=python&logoColor=white" />
        <img src="https://img.shields.io/badge/TypeScript-3178C6?style=flat-square&logo=typescript&logoColor=white" />
        <img src="https://img.shields.io/badge/Linux-FCC624?style=flat-square&logo=linux&logoColor=black" />
      </p>
    </td>

    <td width="42%" valign="top" align="center">
      <!-- Replace with your own custom SVG or stats card -->
      <img src="./assets/telemetry.svg" width="100%" alt="System Telemetry" />
      <br />
      <sub><code>SYS_STATUS: NOMINAL // NODE_01</code></sub>
    </td>
  </tr>
</table>

---

<!-- =========================================================
     3. COLLAPSIBLE RABBIT HOLE (<details>)
     Keeps the main profile uncluttered while inviting clicks.
     ========================================================= -->
<details>
  <summary><code>[ + ] DIAGNOSTICS & ARCHIVE</code></summary>
  <br />

  <blockquote>
    "Not everything pushed to origin stays on <code>main</code>."
  </blockquote>

  <ul>
    <li><b>Public Key Fingerprint:</b> Inspect <code>github.com/YOUR_USERNAME.keys</code></li>
    <li><b>Orphan Sector:</b> <code>git fetch origin void && git checkout void</code></li>
    <li><b>Transmit Key:</b> <a href="https://github.com/YOUR_USERNAME/YOUR_USERNAME/issues/new?title=VERIFY%3A+%5BENTER_KEY%5D&body=Paste+the+decoded+string+above+and+submit.">Submit decoded payload</a></li>
  </ul>
</details>

---

<!-- =========================================================
     4. FOOTER / FAKE ACTION BUTTONS
     Clean social links + one anomaly badge.
     ========================================================= -->
<p align="center">
  <a href="https://your-site.com">
    <img src="https://img.shields.io/badge/Website-111111?style=for-the-badge" />
  </a>
  <a href="https://gist.github.com/YOUR_USERNAME">
    <img src="https://img.shields.io/badge/Field_Logs-111111?style=for-the-badge" />
  </a>
  <a href="https://github.com/YOUR_USERNAME?tab=repositories">
    <img src="https://img.shields.io/badge/0x00-2ea44f?style=for-the-badge" />
  </a>
</p>
