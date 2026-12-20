import os
import re
import unicodedata
from collections import defaultdict
from pathlib import Path
from urllib.parse import quote


STOP_WORDS = {
    "af",
    "ca",
    "de",
    "den",
    "der",
    "det",
    "en",
    "et",
    "for",
    "fra",
    "i",
    "med",
    "og",
    "pa",
    "paa",
    "som",
    "til",
}
TEXT_EXTENSIONS = {".html", ".json", ".txt", ".xml"}


def slugify(value):
    value = value.lower().replace("æ", "ae").replace("ø", "oe").replace("å", "aa")
    value = unicodedata.normalize("NFKD", value).encode("ascii", "ignore").decode()
    return re.sub(r"[^a-z0-9]+", "-", value).strip("-")


def front_matter_value(path, key):
    text = path.read_text(encoding="utf-8-sig")
    match = re.search(rf"(?m)^{re.escape(key)}:\s*(.*?)\s*$", text)
    if not match:
        return None

    value = match.group(1).strip()
    if len(value) >= 2 and value[0] == value[-1] and value[0] in {"'", '"'}:
        value = value[1:-1]
    return value


def recipe_routes(recipe_files):
    recipes = []
    for path in recipe_files:
        title = front_matter_value(path, "title")
        if not title:
            raise ValueError(f"Recipe has no title: {path}")
        recipes.append((path, title, slugify(title)))

    groups = defaultdict(list)
    for recipe in recipes:
        groups[recipe[2]].append(recipe)

    routes = {}
    for base_slug, group in groups.items():
        if len(group) == 1:
            routes[group[0][0]] = base_slug
            continue

        suffix_words = []
        for path, _, _ in group:
            summary = front_matter_value(path, "summary")
            if not summary:
                raise ValueError(
                    f"Recipe needs a summary to distinguish its URL: {path}"
                )
            suffix_words.append(
                [
                    word
                    for word in slugify(summary).split("-")
                    if word not in STOP_WORDS and word not in base_slug.split("-")
                ]
            )

        for length in range(1, max(map(len, suffix_words)) + 1):
            candidates = [
                f"{base_slug}-{'-'.join(words[:length])}"
                for words in suffix_words
            ]
            if len(set(candidates)) == len(group):
                for (path, _, _), route in zip(group, candidates):
                    routes[path] = route
                break
        else:
            titles = ", ".join(str(path) for path, _, _ in group)
            raise ValueError(f"Cannot derive unique URLs for duplicate titles: {titles}")

    if len({route.casefold() for route in routes.values()}) != len(routes):
        raise ValueError("Generated recipe URLs are not unique.")
    return routes


def update_generated_links(output_dir, routes):
    replacements = []
    for path, route in routes.items():
        source_name = f"{path.stem}.html"
        target_name = f"{route}.html"
        if source_name == target_name:
            continue
        replacements.extend(
            (
                (source_name.encode("utf-8"), target_name.encode("ascii")),
                (
                    quote(source_name, safe="").encode("ascii"),
                    quote(target_name, safe="").encode("ascii"),
                ),
            )
        )

    for path in output_dir.rglob("*"):
        if path.is_file() and path.suffix.lower() in TEXT_EXTENSIONS:
            content = path.read_bytes()
            updated = content
            for old, new in replacements:
                updated = updated.replace(old, new)
            if updated != content:
                path.write_bytes(updated)


def main():
    project_dir = Path.cwd()
    output_dir = Path(os.environ.get("QUARTO_PROJECT_OUTPUT_DIR", "docs"))
    if not output_dir.is_absolute():
        output_dir = project_dir / output_dir

    recipe_files = sorted((project_dir / "recipes").glob("*.qmd"))
    routes = recipe_routes(recipe_files)
    recipe_output_dir = output_dir / "recipes"
    rendered = [
        (path, recipe_output_dir / f"{path.stem}.html", f"{route}.html")
        for path, route in routes.items()
    ]

    render_all = os.environ.get("QUARTO_PROJECT_RENDER_ALL") == "1"
    missing = [source for _, source, _ in rendered if not source.exists()]
    if render_all and missing:
        raise FileNotFoundError(f"Missing rendered recipe pages: {missing}")

    staged = []
    for index, (_, source, target_name) in enumerate(rendered):
        if not source.exists():
            continue
        temporary = recipe_output_dir / f".recipe-url-stage-{index}.html"
        if temporary.exists():
            temporary.unlink()
        source.replace(temporary)
        staged.append((temporary, recipe_output_dir / target_name))

    for temporary, target in staged:
        if target.exists():
            target.unlink()
        temporary.replace(target)

    update_generated_links(output_dir, routes)
    print(f"Generated title-based URLs for {len(routes)} recipes.")


if __name__ == "__main__":
    main()
