# Release QA — Edition 01

- Static inventory: 81 HTML pages, 2,808 local links checked, no broken local links or duplicate IDs. 42 selectable questions, 6 multiple-response.
- In-memory Chromium render: all 42 question controls accepted their stored answer key; English/Vietnamese search and glossary filter, assisted mode and theme switching passed. 15 representative pages at 390 px showed no horizontal overflow; no JavaScript exceptions.
- Screenshots use the system font fallback because the test environment cannot load the CDN.
- The environment blocked navigation to localhost and local file URLs. Storage persistence, service-worker installation and offline navigation on a real HTTPS origin, production hosting, iOS Safari and live font rendering have NOT been verified. Use tools/qa_browser.py on an accessible local server for end-to-end testing.
- The question checks verify software behavior, not independent expert certification of every answer.
