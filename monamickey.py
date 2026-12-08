import os
import base64
import random
import webbrowser
import requests
from google.oauth2 import service_account
from google.auth.transport.requests import Request

print("What vibe are you feeling?")
print("Try things like: nature, the sea, night, flowers, mountains, national parks,")
print("war, love, winter, mythology, storms, animals, gardens, the city...")
vibe = input("Painting vibe: ")

search_url = "https://collectionapi.metmuseum.org/public/collection/v1.1/search"
search_data = {
    "q": vibe,
    "medium": "Paintings",
    "hasImages": "true"
}

print(f"\nSearching the Met for '{vibe}'...")
response = requests.get(search_url, params=search_data)

paintings = []
if response.status_code == 200:
    object_ids = response.json()["objectIDs"] or []
    random.shuffle(object_ids)
    print("Looking through the collection for paintings with images...")
    for object_id in object_ids:
        obj_url = f"https://collectionapi.metmuseum.org/public/collection/v1/objects/{object_id}"
        try:
            art = requests.get(obj_url).json()
        except Exception:
            continue
        image = art.get("primaryImageSmall") or art.get("primaryImage")
        if image:
            try:
                if requests.head(image, timeout=8).status_code != 200:
                    continue
            except Exception:
                continue
            paintings.append({
                "title": art["title"],
                "artist": art["artistDisplayName"],
                "image": image
            })
        if len(paintings) == 6:
            break
else:
    print("Met search BROKEN")

if len(paintings) == 0:
    print("No paintings with images found for that vibe. Try another one.")
    raise SystemExit

print()
print(f"Here are your {len(paintings)} paintings:")
for i, p in enumerate(paintings, start=1):
    print(f"  {i}. {p['title']} by {p['artist']}")

cards = ""
for i, p in enumerate(paintings, start=1):
    cards += (f'<div style="text-align:center;max-width:30vw">'
              f'<h1 style="color:#4ea1ff">{i}</h1>'
              f'<img src="{p["image"]}" style="max-width:30vw;border-radius:8px">'
              f'<p>{p["title"]}<br><em>{p["artist"]}</em></p></div>')
chooser = (f'<html><body style="background:#111;color:#eee;font-family:sans-serif;'
           f'text-align:center;padding:20px"><h1>Pick a painting</h1>'
           f'<p>Type its number in the terminal</p>'
           f'<div style="display:flex;gap:20px;justify-content:center;align-items:flex-start;'
           f'flex-wrap:wrap">{cards}</div></body></html>')
with open("choices.html", "w") as f:
    f.write(chooser)
print(f"Opening your {len(paintings)} paintings in the browser...")
webbrowser.open("file://" + os.path.abspath("choices.html"), new=2)

choice = int(input(f"Pick one (1-{len(paintings)}): "))
picked = paintings[choice - 1]
print("You picked:", picked["title"], "by", picked["artist"])

themes = {
    1: ("Fortnite", {
        1: ("Easter Egg",
            "Subtly weave a single small Fortnite easter egg into this painting while keeping it "
            "a genuine classical work of art. Keep the original composition, colors, brushwork and "
            "style fully intact. Make the Fortnite reference small and hidden, like a secret a "
            "viewer has to hunt for."),
        2: ("Battle Royale Vibes",
            "Remix this painting with a few clearly visible Fortnite elements while keeping it "
            "recognizably the same artwork in the same oil-painting style. Add touches like a loot "
            "chest, a pickaxe, a Fortnite llama, or a character wearing a bit of a Fortnite skin. "
            "Playful and obvious, but it should still read as the original masterpiece."),
        3: ("VICTORY ROYALE",
            "Go FULL FORTNITE. Completely reimagine this scene as an epic Fortnite battle while "
            "keeping the painting's composition and hand-painted oil-painting style. Dress the "
            "figures in wild Fortnite skins, add built wooden/metal structures, loot chests, the "
            "purple storm wall, a Fortnite llama, and the battle bus flying in the sky. Maximum "
            "chaos and fun, but still painterly like a museum masterpiece."),
    }),
    2: ("Disney", {
        1: ("Hidden Mickey",
            "Subtly add one small Disney detail to this painting, like a tiny Disney character or an "
            "object from a Disney film, painted naturally into the scene in the same oil-painting "
            "style so it blends in and a viewer has to look closely to spot it. Keep the original "
            "composition, colors and brushwork fully intact. Do not add a flat logo, symbol or "
            "hidden-Mickey shape; it should look hand-painted and belong in the world of the "
            "painting."),
        2: ("With Faith, Trust and Pixie Dust",
            "Remix this painting with a few clearly visible Disney characters and references while "
            "keeping it recognizably the same artwork, painted in the same oil-painting style. "
            "Charming and obvious, but it should still read as the original masterpiece."),
        3: ("WHEN YOU WISH UPON A STAR",
            "Go full Disney. Completely reimagine this scene with beloved Disney characters and magic "
            "while keeping the painting's composition and hand-painted oil-painting style. Maximum "
            "Disney charm, but still painterly like a museum masterpiece."),
    }),
}

print()
print("Pick a theme:")
print("  1. Fortnite")
print("  2. Disney")
theme_choice = int(input("Theme (1 or 2): "))
theme_name, levels = themes[theme_choice]

print()
print(f"How {theme_name} do you want it?")
for n in (1, 2, 3):
    print(f"  {n}. {levels[n][0]}")
level = int(input("Pick a level (1, 2, or 3): "))
level_name, prompt = levels[level]
print(f"{theme_name} intensity:", level_name)

print(f"\nRemixing '{picked['title']}' into {theme_name} ({level_name})...")
print("Painting your masterpiece, this takes about 10-20 seconds...")

image_bytes = requests.get(picked["image"]).content
image_b64 = base64.b64encode(image_bytes).decode()

creds = service_account.Credentials.from_service_account_file(
    "keys/service.json",
    scopes=["https://www.googleapis.com/auth/cloud-platform"],
)
creds.refresh(Request())
token = creds.token

my_headers = {
    "Authorization": f"Bearer {token}",
    "Content-Type": "application/json"
}

project_id = creds.project_id
location = "global"
model = "gemini-2.5-flash-image"

url = f"https://aiplatform.googleapis.com/v1/projects/{project_id}/locations/{location}/publishers/google/models/{model}:generateContent"

data = {
    "contents": [
        {
            "role": "user",
            "parts": [
                {"text": prompt},
                {"inlineData": {"mimeType": "image/jpeg", "data": image_b64}}
            ]
        }
    ],
    "generationConfig": {
        "responseModalities": ["IMAGE"]
    }
}

before_path = "before.jpg"
with open(before_path, "wb") as f:
    f.write(image_bytes)

after_path = "after.png"
got_image = False
reason = None
for attempt in range(3):
    response_remix = requests.post(url, json=data, headers=my_headers)
    if response_remix.status_code != 200:
        reason = response_remix.text[:200]
    else:
        candidate = response_remix.json()["candidates"][0]
        reason = candidate.get("finishReason")
        for part in candidate.get("content", {}).get("parts", []):
            inline = part.get("inlineData") or part.get("inline_data")
            if inline:
                with open(after_path, "wb") as f:
                    f.write(base64.b64decode(inline["data"]))
                got_image = True
    if got_image:
        break
    if attempt < 2:
        print("No image that time, trying again...")

if not got_image:
    print()
    print("The AI didn't return an image after 3 tries (reason:", reason, ")")
    print("Try a lower intensity level, or a different painting.")
    raise SystemExit

html = f"""<html>
<body style="background:#111;color:#eee;font-family:sans-serif;text-align:center;padding:20px">
  <h1>{picked['title']} by {picked['artist']}</h1>
  <h2>{theme_name}: {level_name}</h2>
  <div style="display:flex;gap:24px;justify-content:center;align-items:flex-start;flex-wrap:wrap">
    <div><h3>BEFORE</h3><img src="before.jpg" style="max-width:45vw;border-radius:8px"></div>
    <div><h3>AFTER</h3><img src="after.png" style="max-width:45vw;border-radius:8px"></div>
  </div>
</body>
</html>"""
page_path = "before_after.html"
with open(page_path, "w") as f:
    f.write(html)

print()
print("Saved:", before_path, "and", after_path)
print("Opening before/after page:", page_path)
webbrowser.open("file://" + os.path.abspath(page_path), new=2)
