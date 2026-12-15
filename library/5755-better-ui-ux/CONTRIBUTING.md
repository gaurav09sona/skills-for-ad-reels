# Contributing to Better-UI-UX

Thank you for your interest in contributing! This guide will help you get started.

## Getting Started

1. Fork the repository
2. Clone your fork:
   ```bash
   git clone https://github.com/your-username/Better-UI-UX.git
   cd Better-UI-UX
   ```
3. Install dependencies:
   ```bash
   npm install
   ```
4. Build the project:
   ```bash
   npm run build
   ```

## Development Workflow

- Use `npm run dev` to run the server in development mode
- Use `npm run watch` to automatically rebuild on changes
- Run `npm test` to verify your changes before submitting

## Project Structure

```
Better-UI-UX/
  SKILL.md            # Agent skill instructions
  skill.json          # Skill manifest
  .claude-plugin/     # Claude Code plugin files
  src/                # TypeScript source code
    index.ts          # MCP server entry point
    tools/            # Tool implementations
    utils/            # Utility functions
    knowledge/        # Legacy data (CSS templates)
  data/               # Curated data files
    palettes.json     # 170+ color palettes
    fonts.json        # Font pair database
    icons.json        # Icon library metadata
  test-mcp.js         # Test suite
```

## Adding Palettes

To add a new color palette, edit `data/palettes.json`. Each palette should follow this structure:

```json
{
  "id": "your-palette-name",
  "name": "Your Palette Name",
  "colors": ["#primary", "#secondary", "#accent", "#background", "#text"],
  "moods": ["mood1", "mood2"],
  "industry": ["industry1", "industry2"],
  "style": ["style1", "style2"]
}
```

## Adding Icon Templates

To add a new icon template, edit `src/tools/generateIcon.ts` and add an entry to the `ICON_TEMPLATES` object. Use only primitive shapes (circle, rect, line, path, polygon, ellipse).

## Code Style

- All code and comments must be in English
- Use TypeScript strict mode
- Follow existing patterns in the codebase
- Keep functions focused and well-documented

## Pull Request Process

1. Create a feature branch from `main`
2. Make your changes
3. Run `npm run build` and `npm test` to verify
4. Submit a pull request with a clear description of your changes

## Reporting Issues

Use the GitHub issue tracker to report bugs or suggest features. Include:
- Steps to reproduce (for bugs)
- Expected vs actual behavior
- Your environment (Node.js version, OS)

## License

By contributing, you agree that your contributions will be licensed under the MIT License.
