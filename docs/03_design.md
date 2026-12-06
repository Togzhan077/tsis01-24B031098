# Design and UML

One static page per language shares a build template and translation catalog. The browser loads a language page and one stylesheet over HTTPS. Navigation uses anchors in the current page. Language controls use native GET forms that open the matching language page and take the visitor to its introduction. No client data storage or server-side application is required.

## Decisions

1. Static pages versus runtime translation. Separate HTML supports browser language detection and works with scripting off. A shared generator keeps the pages aligned, at the cost of rebuilding generated HTML after edits.
2. GitHub profile versus an on-site form. The profile provides a professional contact route without collecting visitor input. It introduces an external destination and offers no private messaging through the portfolio itself.
3. System fonts and CSS-only artwork. These remove remote asset requests and simplify licensing. Typography can vary by operating system.

Editable diagram sources are in diagrams/. The language-selection sequence and deployment components describe the site's runtime design.
