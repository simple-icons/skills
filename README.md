# Simple Icons Skills

Agent skills for contributing to and maintaining Simple Icons.

- [`simple-icons-icon-convert`](skills/simple-icons-icon-convert/SKILL.md) uses [Singlepath](https://github.com/LitoMore/singlepath) to convert a source SVG into a monochrome Simple Icons SVG, check the filename and compare the result with the original.
- [`simple-icons-icon-review`](skills/simple-icons-icon-review/SKILL.md) compares a PR or local SVG with the original brand mark and checks source URLs and brand colors in `data/simple-icons.json`. It measures area and contour differences before and after alignment and generates layered Inkscape overlays and color-coded SVG differences.
- [`simple-icons-tos-review`](skills/simple-icons-tos-review/SKILL.md) reviews brand terms, trademark guidelines, and logo licenses for icon requests and recommends a permissions status.

## Convert an SVG

Use Node.js 22.18 or later. From your project directory, install both skills and Singlepath's runtime dependencies. These commands assume a project install under `.agents/skills`. If your agent uses another directory, adjust the `--prefix` path.

```sh
npx skills add LitoMore/singlepath
npx skills add simple-icons/skills --skill simple-icons-icon-convert
npm ci --prefix .agents/skills/singlepath --workspaces=false --omit=dev --ignore-scripts
```

If you only install `simple-icons-icon-convert`, the agent can read the [Singlepath instructions](https://github.com/LitoMore/singlepath/blob/main/SKILL.md) online and run `npx singlepath`.

Try asking your agent to convert a local file.

> Use `$simple-icons-icon-convert` to convert `mark.svg` for Simple Icons. The brand name is Example. Show me the preview.

## License

MIT
