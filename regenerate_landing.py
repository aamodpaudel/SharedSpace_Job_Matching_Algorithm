import re
import os

source = r"d:\sharedspace\index.html"
target = r"d:\sharedspace\core_app\templates\core_app\landing.html"

with open(source, "r", encoding="utf-8") as f:
    html = f.read()

# 1. Replace style block with link and local cursor style
style_replacement = """<link rel="stylesheet" href="{% static 'css/theme.css' %}">
  <style>
    /* ── LOCAL CURSOR OVERRIDE ── */
    body { cursor: none !important; }
    #cur {
      position: fixed; width: 8px; height: 8px;
      background: var(--white); border-radius: 50%;
      pointer-events: none; z-index: 9999;
      transform: translate(-50%,-50%);
      mix-blend-mode: difference;
      transition: width 0.15s, height 0.15s;
      will-change: left, top;
    }
    #cur.big { width: 44px; height: 44px; }
  </style>"""

html = re.sub(r"<style>.*?</style>", style_replacement, html, flags=re.DOTALL)

# 2. Prepend load static
html = "{% load static %}\n" + html

# 3. Replace all links to #join to account_login
html = html.replace('href="#join"', 'href="{% url \'account_login\' %}"')

# 4. Replace handleEmail() in buttons to redirect correctly
login_url = "{% url 'account_login' %}"
html = html.replace('onclick="handleEmail()"', f'onclick="window.location.href=\'{login_url}\'"')

with open(target, "w", encoding="utf-8") as f:
    f.write(html)

print("Regenerated landing.html successfully.")
