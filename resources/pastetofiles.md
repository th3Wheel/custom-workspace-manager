# Paste Clipboard to Files: Quick Instructions

Marketplace:
<https://marketplace.visualstudio.com/items?itemName=RonPark.paste-clipboard-to-files>

## What It Does

`Paste Clipboard to Files` creates one or more files from clipboard text that includes file path headers.

## Install

1. Open VS Code.
2. Open Extensions (`Ctrl+Shift+X`).
3. Search for `Paste Clipboard to Files`.
4. Install the extension by `RonPark`.

## Use It

1. Copy text in this format:

```text
# src/index.js
console.log('Hello World');

# src/styles.css
body {
    margin: 0;
}

# Dockerfile
FROM node:16
```

1. In VS Code, run:
   - `Ctrl+Alt+Shift+V` on Windows/Linux
   - `Cmd+Alt+Shift+V` on macOS
   - Or run `Paste Clipboard Content as Files` from Command Palette.

2. The extension creates the files under the current workspace root.

## Supported Path Header Formats

```text
# path/to/file.ext
// path/to/file.ext
# `path/to/file.ext`
// `path/to/file.ext`
```

## Markdown Code Block Support

You can also paste markdown-style blocks:

````markdown
# src/example.js

```javascript
function hello() {
  console.log("Hello");
}
```
````

## Configuration

You can configure extensionless file names in VS Code settings:

```json
{
  "pasteClipboardToFiles.extensionlessFiles": [
    "dockerfile",
    "makefile",
    "jenkinsfile",
    "vagrantfile",
    "brewfile",
    "gemfile",
    "procfile",
    "dockerignore",
    "gitignore",
    "env",
    "bashrc",
    "zshrc",
    "vimrc",
    "tmux.conf"
  ]
}
```

## File Path Rules

Recognized paths include:

- Files with extensions (example: `file.txt`, `script.js`)
- Known extensionless files from settings
- Names like `Dockerfile`, `Makefile`
- Hidden files like `.gitignore`, `.env`

## Requirements

- VS Code 1.75.0 or newer
- An open workspace folder

## Notes

- Files are created relative to the first workspace folder.
- Keyboard shortcut can be changed in VS Code Keyboard Shortcuts.
