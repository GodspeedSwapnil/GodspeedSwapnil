# Maintenance

Everything is drawn by Python 3.10+ with the standard library. There is nothing to install.

## Regenerate

```bash
python scripts/generate_assets.py              # hero, projects, toolbox, footer...
python scripts/generate_activity.py            # fetch public activity, redraw if it changed
python scripts/generate_activity.py --offline  # redraw activity from saved data
python scripts/check.py                        # validate the README and every SVG
```

Artwork uses fixed random seeds, so a run without code changes leaves git clean.

## Where things live

| To change | Edit |
|---|---|
| Colours, pixel engine, animation helpers | `scripts/profile_art/core.py` |
| The goblin, its moods and walk cycle | `scripts/profile_art/goblin.py` |
| City, sky, desk props | `scripts/profile_art/scene.py` |
| Hero and footer composition, subtitle | `scripts/profile_art/hero.py` |
| Terminal, toolbox, dialogue, buttons | `scripts/profile_art/panels.py` |
| Project diagrams and legends | `scripts/profile_art/projects.py` |
| Dashboard and contribution walk | `scripts/profile_art/activity.py` |
| Repositories listed under "Latest project pushes" | `PROJECTS` in `scripts/generate_activity.py` |

Files ending in `-small` are phone layouts, chosen by `<picture>` below 600 px.

One rule keeps the art robust: the un-animated markup is the finished picture. Animations
only leave that state and return to it, which is also what reduced-motion visitors see.

## Automatic updates

`.github/workflows/update-profile.yml` runs daily and on demand (Actions > Update profile
activity > Run workflow). It commits only when the numbers or the calendar change.

- It uses the built-in `GITHUB_TOKEN`; no secret needs to be created.
- That token sees public data: public contributions, repositories, languages and push dates.
  If you enable "Include private contributions on my profile", GitHub may add anonymous
  private counts to the calendar. Nothing else private is requested.
- If a request fails or is rate limited, the run logs a warning and keeps the existing files.
- GitHub can disable schedules in repositories without activity for 60 days. Re-enable the
  workflow from the Actions tab if that happens.
- If the push is refused, allow it under Settings > Actions > General > Workflow permissions.

Stars appear on the dashboard once there is at least one. A current streak appears from two days.

## Credits

Technology logos come from [Simple Icons](https://simpleicons.org) (CC0). The logos remain
trademarks of their owners. All other artwork is original to this repository.
