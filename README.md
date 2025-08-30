# WebGen - AI-Powered Web Development & Integration Suite

**WebGen** is a powerful command-line tool that uses AI to accelerate web development. It can generate CSS for HTML, create entire web projects from scratch, and even build frontends for your backend code.

## Features

*   **Generate CSS:** Automatically create modern, responsive CSS for your HTML files.
*   **Process Projects:** Recursively process entire project directories, generating CSS for all HTML files.
*   **Backend to Frontend:** Analyze your backend code and generate a complete frontend interface.
*   **Local Server:** Serve your generated projects with a built-in web server.
*   **File Finder:** Easily find files in your project using glob patterns.
*   **File Lister:** List files and directories with options to show hidden files.

## Installation

1.  Clone the repository:

    ```bash
    git clone https://github.com/frederickabrah/WebGen.git
    ```

2.  Install the dependencies:

    ```bash
    pip install -r requirements.txt
    ```

3.  Install the package:

    ```bash
    python setup.py install
    ```

## Usage

```bash
webgen [command] [options]
```

### Commands

*   `process <input> <output>`: Process a single HTML file.
*   `project <input> <output>`: Process an entire project directory.
*   `backend <input> <output>`: Generate a frontend from backend code.
*   `serve <path>`: Host a generated project.
*   `list <path>`: List files in a directory.
*   `find <path> <pattern>`: Find files in a directory.

### Options

*   `--hidden`: Show hidden files (for the `list` command).

## Configuration

WebGen uses the Gemini API and can be configured via `webgen.json` or environment variables.

**Configuration Precedence (highest to lowest):**

1.  `webgen.json` (recommended for project-specific settings)
2.  `config.txt` (legacy, still supported for API key)
3.  Environment Variable (`GEMINI_API_KEY`)

**`webgen.json` Example:**

Create a `webgen.json` file in the root of your project:

```json
{
    "api_key": "YOUR_GEMINI_API_KEY",
    "tool_name": "WebGen",
    "version": "4.0.0",
    "author": "SinisterX",
    "website": "https://github.com/frederickabrah/WebGen",
    "debug_mode": false,
    "default_output_dir": "./generated_projects"
}
```

## Contributing

We welcome contributions to WebGen! If you'd like to contribute, please follow these steps:

1.  Fork the repository.
2.  Create a new branch for your feature or bug fix.
3.  Make your changes and ensure they adhere to the existing code style.
4.  Write tests for your changes (if applicable).
5.  Submit a pull request with a clear description of your changes.