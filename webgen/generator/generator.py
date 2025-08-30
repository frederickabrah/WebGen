from pathlib import Path
from colorama import Fore, Style
import time
import re
from webgen.utils.utils import send_request, read_file, save_file, DEBUG_MODE


class Generator:
    def __init__(self, preprocessor: str = "none", framework: str = "none"):
        self.preprocessor = preprocessor
        self.framework = framework
        self.css_prompt = (
            "Generate modern CSS for the following HTML content.\n{html}\n"
            "Rules: Use CSS Grid, Flexbox, mobile-first design, "
            "and include hover effects. "
            f"Return ONLY the valid {self.preprocessor.upper()} code. "
            "DO NOT include any conversational text, explanations, "
            "or markdown formatting (e.g., ```css). "
        )
        self.html_prompt = (
            "Based on the following HTML and CSS, generate a complete, modern, "
            "and semantic HTML5 document. "
            "Ensure the HTML properly links to the provided CSS file, which "
            "will be located at 'styles/main.css' relative to the HTML file. "
            "DO NOT include any conversational text, explanations, "
            "or markdown formatting (e.g., ```html). "
            "Return ONLY the HTML content.\nHTML:\n{html}\nCSS:\n{css}"
        )
        self.backend_prompt = (
            "Analyze the following backend code and generate a complete and modern "
            "frontend that interacts with its API endpoints. "
            "The frontend should be visually appealing and user-friendly, using "
            "a professional color scheme and responsive design.\n\n"
            "Backend Code:\n"
            "{backend}\n\n"
            "**Instructions:**\n"
            "1.  **Identify API Endpoints:** Detect all API routes, their methods "
            "(GET, POST, PUT, DELETE), and expected request/response formats.\n"
            "2.  **Generate HTML Structure:** Create a semantic HTML5 structure with "
            "forms for POST/PUT requests, and data displays for GET requests.\n"
            "3.  **Generate CSS:** Create a 'styles/main.css' file with modern, "
            "responsive CSS. Use a consistent and professional color palette. "
            "Employ CSS Grid and Flexbox for layout.\n"
            "4.  **Generate JavaScript:** Create a 'scripts/main.js' file to handle "
            "API interactions. Use the Fetch API for all requests. The script "
            "should be well-structured and include comments.\n"
            "5.  **File Linking:** Ensure the HTML file properly links to the CSS "
            "and JavaScript files.\n"
            "6.  **Output:** Return ONLY the complete HTML, CSS, and JavaScript code, "
            "each enclosed in its respective markdown block (e.g., ```html, ```css, ```javascript)."        )
        self.component_prompt = (
            "Generate a UI component based on the following description.\n"
            "Description: {description}\n"
            "Generate the HTML, CSS, and JavaScript for the component. "
            "Return ONLY the complete HTML, CSS, and JavaScript code, "
            "each enclosed in its respective markdown block (e.g., ```html, ```css, ```javascript)."
        )
        self.react_prompt = (
            "Generate a React component based on the following description.\n"
            "Description: {description}\n"
            "Generate the JSX and CSS for the component. "
            "Return ONLY the complete JSX and CSS code, "
            "each enclosed in its respective markdown block (e.g., ```jsx, ```css)."
        )
        self.vue_prompt = (
            "Generate a Vue component based on the following description.\n"
            "Description: {description}\n"
            "Generate the template, script, and style blocks for the component. "
            "Return ONLY the complete Vue component code, "
            "enclosed in a ```vue markdown block."
        )
        self.svelte_prompt = (
            "Generate a Svelte component based on the following description.\n"
            "Description: {description}\n"
            "Generate the script, style, and template blocks for the component. "
            "Return ONLY the complete Svelte component code, "
            "enclosed in a ```svelte markdown block."
        )

    def _rewrite_links(self, html_content: str, file_map: dict,
                       current_file_stem: str) -> str:
        def replace_link(match):
            original_href = match.group(1)
            # Check if the link is to another HTML file we processed
            if (
                original_href.endswith('.html') and
                original_href != f"{current_file_stem}.html"
            ):
                target_stem = Path(original_href).stem
                if target_stem in file_map:
                    # Construct the new relative path:
                    # ../target_folder/index.html
                    return f'href="../{target_stem}/index.html"'
            return match.group(0)  # Return original if no change needed

        # Regex to find href attributes
        # This is a simplified regex and might need to be more robust
        # for complex HTML
        rewritten_html = re.sub(r'href="([^"]+\.html)"', replace_link,
                                html_content)
        return rewritten_html

    def process_file(self, input_file: str, output_dir: str):
        html_content = read_file(input_file)
        if not html_content:
            print(f"{Fore.RED}✗ Failed to read input file.{Style.RESET_ALL}")
            return
        css_output = send_request(self.css_prompt.format(html=html_content))
        time.sleep(2)  # Add a delay to avoid rate limiting
        updated_html = send_request(self.html_prompt.format(css=css_output,
                                                             html=html_content))
        output_path = self._get_output_path(input_file, output_dir)
        self._save_files(updated_html, css_output, output_path)

    def process_project(self, input_dir: str, output_dir: str):
        input_path = Path(input_dir)
        output_path_root = Path(output_dir)
        output_path_root.mkdir(parents=True, exist_ok=True)

        if not input_path.exists() or not input_path.is_dir():
            print(f"{Fore.RED}✗ Input directory '{input_dir}' not found or "
                  f"is not a directory.{Style.RESET_ALL}")
            return

        all_html_content = ""
        html_files = list(input_path.rglob("*.html"))
        if not html_files:
            print(f"{Fore.YELLOW}⚠ No HTML files found in '{input_dir}'."
                  f"{Style.RESET_ALL}")
            return

        file_stems = [f.stem for f in html_files]

        # Collect all HTML content for global CSS generation
        for html_file in html_files:
            content = read_file(str(html_file))
            if content:
                all_html_content += content + "\n<!-- Separator -->\n"

        # Generate global CSS
        print(f"{Fore.CYAN}Generating global CSS for the project...{Style.RESET_ALL}")
        global_css_content = send_request(
            self.css_prompt.format(html=all_html_content)
        )
        time.sleep(2)  # Add a delay to avoid rate limiting

        # Save global CSS
        global_css_dir = output_path_root / 'styles'
        global_css_dir.mkdir(exist_ok=True)
        save_file(global_css_dir / 'main.css', global_css_content)
        print(f"{Fore.GREEN}✓ Global CSS saved to "
              f"{global_css_dir / 'main.css'}{Style.RESET_ALL}")

        # Process individual HTML files
        for html_file in html_files:
            if DEBUG_MODE:
                print(f"Processing file: {html_file}")
            relative_path = html_file.relative_to(input_path)
            output_file_dir = output_path_root / relative_path.parent
            output_file_dir.mkdir(parents=True, exist_ok=True)

            html_content = read_file(str(html_file))
            if not html_content:
                continue

            # Extract and generate components
            html_content = self._process_components_in_html(
                html_content, output_path_root / "components"
            )

            # Modify HTML to link to central CSS
            # Determine relative path to central CSS from current HTML file's
            # output location
            depth = len(output_file_dir.relative_to(output_path_root).parts)
            css_link_prefix = "../" * depth
            central_css_link = f"{css_link_prefix}styles/main.css"

            # Ensure the HTML has a <head> and link to the central CSS
            if "<head>" not in html_content:
                html_content = html_content.replace(
                    "<html>", "<html>\n<head>\n</head>", 1
                )
            if (
                "<link rel='stylesheet'" not in html_content and
                "<link rel=\"stylesheet\"" not in html_content
            ):
                head_close_index = html_content.find("</head>")
                if head_close_index != -1:
                    link_tag = (
                        f"\n<link rel='stylesheet' "
                        f"href='{central_css_link}'>\n"
                    )
                    html_content = (
                        html_content[:head_close_index] +
                        link_tag +
                        html_content[head_close_index:]
                    )
            else:
                # If a stylesheet link already exists, update its href
                html_content = re.sub(
                    r"<link rel=['\"]stylesheet['\"](?:[^>]*?)href=['\"][^'\"]*?['\"](?:[^>]*?)>",
                    f"<link rel='stylesheet' href='{central_css_link}'>",
                    html_content
                )

            # Rewrite inter-page links
            updated_html = self._rewrite_links(html_content, file_stems,
                                               html_file.stem)

            # Save the modified HTML file
            save_file(output_file_dir / 'index.html', updated_html)
            print(f"{Fore.GREEN}✓ Processed and saved {html_file.name} to "
                  f"{output_file_dir / 'index.html'}{Style.RESET_ALL}")

    def process_backend(self, backend_file: str, output_dir: str):
        backend_code = read_file(backend_file)
        if not backend_code:
            print(f"{Fore.RED}✗ Failed to read backend file.{Style.RESET_ALL}")
            return

        frontend_output = send_request(
            self.backend_prompt.format(backend=backend_code)
        )
        time.sleep(2)  # Add a delay to avoid rate limiting

        # Parse the output to extract HTML, CSS, and JavaScript
        html_match = re.search(r"```html\n(.*?)\n```", frontend_output, re.DOTALL)
        css_match = re.search(r"```css\n(.*?)\n```", frontend_output, re.DOTALL)
        js_match = re.search(r"```javascript\n(.*?)\n```", frontend_output, re.DOTALL)

        html_code = html_match.group(1).strip() if html_match else ""
        css_code = css_match.group(1).strip() if css_match else ""
        js_code = js_match.group(1).strip() if js_match else ""

        if not html_code:
            print(f"{Fore.RED}✗ Failed to generate HTML code.{Style.RESET_ALL}")
            return

        output_path = self._get_output_path(backend_file, output_dir)
        self._save_backend_files(html_code, css_code, js_code, output_path)

    def _get_output_path(self, input_path: str, output_dir: str) -> Path:
        base_name = Path(input_path).stem
        return Path(output_dir) / base_name

    def _save_files(self, html: str, css: str, output_path: Path):
        save_file(output_path / 'index.html', html)
        css_dir = output_path / 'styles'
        
        css_extension = ".css"
        if self.preprocessor == "sass":
            css_extension = ".scss"
        elif self.preprocessor == "less":
            css_extension = ".less"

        save_file(css_dir / f'main{css_extension}', css)

    def _save_backend_files(self, html: str, css: str, js: str, output_path: Path):
        save_file(output_path / 'index.html', html)
        if css:
            css_dir = output_path / 'styles'
            save_file(css_dir / 'main.css', css)
        if js:
            js_dir = output_path / 'scripts'
            save_file(js_dir / 'main.js', js)

    def process_component(self, description: str, output_dir: str):
        if self.framework == "react":
            prompt = self.react_prompt.format(description=description)
            file_extension = ".jsx"
        elif self.framework == "vue":
            prompt = self.vue_prompt.format(description=description)
            file_extension = ".vue"
        elif self.framework == "svelte":
            prompt = self.svelte_prompt.format(description=description)
            file_extension = ".svelte"
        else:
            prompt = self.component_prompt.format(description=description)
            file_extension = ".html"

        component_output = send_request(prompt)
        time.sleep(2)  # Add a delay to avoid rate limiting

        if self.framework in ["vue", "svelte"]:
            code_match = re.search(r"```[a-z]*\n(.*?)\n```", component_output, re.DOTALL)
            code = code_match.group(1).strip() if code_match else ""
            if not code:
                print(f"{Fore.RED}✗ Failed to generate component code.{Style.RESET_ALL}")
                return
            output_path = Path(output_dir)
            save_file(output_path / f"Component{file_extension}", code)
        elif self.framework == "react":
            jsx_match = re.search(r"```jsx\n(.*?)\n```", component_output, re.DOTALL)
            css_match = re.search(r"```css\n(.*?)\n```", component_output, re.DOTALL)
            jsx_code = jsx_match.group(1).strip() if jsx_match else ""
            css_code = css_match.group(1).strip() if css_match else ""
            if not jsx_code:
                print(f"{Fore.RED}✗ Failed to generate component code.{Style.RESET_ALL}")
                return
            output_path = Path(output_dir)
            save_file(output_path / "Component.jsx", jsx_code)
            if css_code:
                save_file(output_path / "Component.css", css_code)
        else:
            # Parse the output to extract HTML, CSS, and JavaScript
            html_match = re.search(r"```html\n(.*?)\n```", component_output, re.DOTALL)
            css_match = re.search(r"```css\n(.*?)\n```", component_output, re.DOTALL)
            js_match = re.search(r"```javascript\n(.*?)\n```", component_output, re.DOTALL)

            html_code = html_match.group(1).strip() if html_match else ""
            css_code = css_match.group(1).strip() if css_match else ""
            js_code = js_match.group(1).strip() if js_match else ""

            if not html_code:
                print(f"{Fore.RED}✗ Failed to generate HTML code.{Style.RESET_ALL}")
                return

            output_path = Path(output_dir)
            self._save_backend_files(html_code, css_code, js_code, output_path)

    def _process_components_in_html(self, html_content: str, components_output_dir: Path) -> str:
        # Ensure the components output directory exists
        components_output_dir.mkdir(parents=True, exist_ok=True)

        # Regex to find component description comments
        # Example: <!-- webgen:component description="A simple button" -->
        component_pattern = r"<!--\s*webgen:component\s+description=\"([^\"]+)\"\s*-->"

        def replace_component_comment(match):
            description = match.group(1)
            # Sanitize description to create a valid component name
            component_name = re.sub(r'[^a-zA-Z0-9_]', '', description.replace(" ", ""))
            if not component_name:
                component_name = "GeneratedComponent" # Fallback name

            # Generate the component using the existing process_component logic
            # We need to pass the components_output_dir directly
            # Note: process_component expects a string path for output_dir
            self.process_component(description, str(components_output_dir))

            # Determine the tag to insert based on the framework
            if self.framework == "react":
                return f"<{component_name} />"
            elif self.framework == "vue":
                return f"<{component_name}></{component_name}>"
            elif self.framework == "svelte":
                return f"<{component_name}/>"
            else:
                # For plain HTML, we might just return a div with an ID or class
                # and expect the generated component to be included via JS later
                return f"<div id=\"{component_name}\"></div>"

        updated_html_content = re.sub(component_pattern, replace_component_comment, html_content)
        return updated_html_content
