"""Builds the email's browser preview (index.html) and its Mailchimp copy (template-mailchimp.html) from its template.

The template (template.html) is what goes into Klaviyo: full image URLs and template tags. The preview is the same
email with the tags filled with sample values, so it reads well in a browser. It keeps the full image URLs, so its code
pasted into a platform still shows the images. The Mailchimp copy is the template with its tags translated.

Usage: python build_preview.py
"""
import pathlib

HERE = pathlib.Path(__file__).parent

# Klaviyo template tags, and the sample values the preview shows instead
SAMPLES = {
    "{{ first_name|default:'there' }}": "Alex",
    "{% web_view_link %}": "./",
    "{% manage_preferences_link %}": "#preferences",
    "{% unsubscribe_link %}": "#unsubscribe",
    "{{ organization.name }}": "Kiln &amp; Tide",
    "{{ organization.full_address }}": "12 Harbour Lane, Seaside",
}

# The Mailchimp copy: the template's tags translated (longest first), and what it must not keep
KLAVIYO_TO_MAILCHIMP = {
    "Klaviyo-ready, with the template tags first_name (with a default), web_view_link, unsubscribe_link,\n    manage_preferences_link and organization.name / organization.full_address.":
        "Mailchimp copy of template.html (built by build_preview.py), with the merge tags FNAME (with a\n    fallback), ARCHIVE, UNSUB, UPDATE_PROFILE, LIST:COMPANY and LIST:ADDRESSLINE.",
    "{{ first_name|default:'there' }}": "*|IF:FNAME|**|FNAME|**|ELSE:|*there*|END:IF|*",
    "{% web_view_link %}": "*|ARCHIVE|*",
    "{% manage_preferences_link %}": "*|UPDATE_PROFILE|*",
    "{% unsubscribe_link %}": "*|UNSUB|*",
    "{{ organization.name }}, {{ organization.full_address }}": "*|LIST:COMPANY|*, *|LIST:ADDRESSLINE|*",
    "{{ organization.name }}": "*|LIST:COMPANY|*",
    "utm_source=klaviyo": "utm_source=mailchimp",
}
MAILCHIMP_BANNED = ("{{", "{%", "klaviyo")
LEFTOVERS = ("*|", "{{", "{%")


def fill(html: str, tags: dict) -> str:
    for tag, value in tags.items():
        html = html.replace(tag, value)
    return html


def write(name: str, html: str) -> None:
    (HERE / name).write_text(html, encoding="utf-8", newline="\n")
    print(f"built {name} ({len(html.encode('utf-8')) // 1024} KB)")


def build() -> None:
    template = (HERE / "template.html").read_text(encoding="utf-8")
    preview = fill(template, SAMPLES)
    left = [mark for mark in LEFTOVERS if mark in preview]
    if left:
        raise SystemExit(f"a tag has no sample value ({', '.join(left)})")
    write("index.html", preview)
    copy = fill(template, KLAVIYO_TO_MAILCHIMP)
    kept = [mark for mark in MAILCHIMP_BANNED if mark in copy.lower()]
    if kept:
        raise SystemExit(f"template-mailchimp.html: still has {', '.join(kept)}")
    write("template-mailchimp.html", copy)


if __name__ == "__main__":
    build()
