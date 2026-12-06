# Design and UML

Twenty-four static pages share one build template and translation catalog. Each of the eight sections has a separate URL in Kazakh, Russian and English. Navigation links open only their named section. Native language forms preserve the current section across languages. The browser loads the HTML and shared stylesheet over HTTPS. The homepage also loads the portfolio portrait. No client data storage or server-side application is required.

## Decisions

1. Static pages versus runtime translation. Separate HTML supports browser language detection and works with scripting off. A shared generator keeps the pages aligned, at the cost of rebuilding generated HTML after edits.
2. GitHub profile versus an on-site form. The profile provides a professional contact route without collecting visitor input. It introduces an external destination and offers no private messaging through the portfolio itself.
3. System fonts and a locally stored portrait. These avoid external font and image services. The original portrait increases the homepage payload, which is measured against a 250 KB budget. Typography can vary by operating system.

Editable diagram sources are in diagrams/. The language-selection sequence and deployment components describe the site's runtime design.
