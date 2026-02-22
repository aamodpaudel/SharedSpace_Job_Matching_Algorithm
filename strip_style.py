import re

path = r"d:\sharedspace\core_app\templates\core_app\landing.html"
with open(path, "r", encoding="utf-8") as f:
    text = f.read()

text = re.sub(r"<style>.*?</style>", '<link rel="stylesheet" href="{% static \'css/theme.css\' %}">', text, flags=re.DOTALL)

with open(path, "w", encoding="utf-8") as f:
    f.write(text)
