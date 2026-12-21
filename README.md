# Simple Icons Skills

Agent skills for contributing to and maintaining Simple Icons.

- [`simple-icons-icon-convert`](skills/simple-icons-icon-convert/SKILL.md) uses [Singlepath](https://github.com/LitoMore/singlepath) to convert a source SVG into a monochrome Simple Icons SVG, check the filename and compare the result with the original.
- [`simple-icons-icon-review`](skills/simple-icons-icon-review/SKILL.md) compares a PR or local SVG with the original brand mark and checks source URLs and brand colors in `data/simple-icons.json`. It assesses whether paths can use fewer nodes, measures area and contour differences before and after alignment, and generates layered Inkscape overlays and color-coded SVG differences.
- [`simple-icons-tos-review`](skills/simple-icons-tos-review/SKILL.md) reviews brand terms, trademark guidelines, and logo licenses for icon requests and recommends a permissions status.

The conversion and review skills share [icon quality guidelines](references/icon-quality.md) for deciding when to simplify paths and how to check the result.

## License

MIT
