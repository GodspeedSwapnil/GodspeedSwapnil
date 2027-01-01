"""Draw every static asset: hero, terminal, project cards, toolbox, dialogue, buttons, footer.

Usage: python scripts/generate_assets.py
Output is deterministic, so running it without code changes leaves git clean.
"""

from profile_art import hero, panels, projects


def main() -> None:
    hero.hero().save("hero.svg")
    hero.hero_small().save("hero-small.svg")
    hero.footer().save("footer.svg")
    hero.footer(small=True).save("footer-small.svg")
    for name, draw in (("terminal", panels.terminal), ("toolbox", panels.toolbox), ("goblin-says", panels.dialogue)):
        draw().save(f"{name}.svg")
        draw(small=True).save(f"{name}-small.svg")
    for key in projects.PROJECTS:
        projects.project(key).save(f"projects/{key}.svg")
        projects.project(key, small=True).save(f"projects/{key}-small.svg")
    for key in panels.BUTTON_ART:
        panels.button(key).save(f"buttons/{key}.svg")
    panels.divider().save("divider.svg")


if __name__ == "__main__":
    main()
