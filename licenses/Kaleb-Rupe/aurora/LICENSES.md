# Third-party licenses

Aurora is built on open source. The load-bearing dependencies and their
licenses:

| Project | License | Role |
| --- | --- | --- |
| Tauri 2 | MIT / Apache-2.0 | Desktop shell and IPC |
| React | MIT | UI runtime |
| xterm.js (`@xterm/xterm`, `@xterm/addon-fit`) | MIT | Terminal rendering |
| portable-pty | MIT | PTY plumbing for real `claude` processes |
| rfd | MIT | Native file dialogs |
| serde / serde_json | MIT / Apache-2.0 | Config serialization |
| Vite | MIT | Dev server and bundling |
| TypeScript | Apache-2.0 | Types |

Claude Code itself is Anthropic's first-party CLI; Aurora shells the real
binary and adds nothing between it and Anthropic's services.

Full license texts ship with each package in `node_modules/` and the Cargo
registry cache; run `cargo license` or `bunx license-checker` for the
exhaustive tree.
