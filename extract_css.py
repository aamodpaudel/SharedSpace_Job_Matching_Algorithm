import re

with open(r"d:\sharedspace\index.html", "r", encoding="utf-8") as f:
    html = f.read()

# find css
match = re.search(r"<style>(.*?)</style>", html, re.DOTALL)
if match:
    css = match.group(1).strip()
    with open(r"d:\sharedspace\static\css\theme.css", "w", encoding="utf-8") as f:
        f.write(css)
        print("CSS extracted successfully")
