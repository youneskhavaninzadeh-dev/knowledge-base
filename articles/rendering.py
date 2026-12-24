import markdown
import nh3


def render_markdown(text):
    """Markdown to HTML, sanitised so that article authors cannot inject scripts."""
    html = markdown.markdown(text, extensions=["fenced_code", "tables", "nl2br"])
    return nh3.clean(html)
