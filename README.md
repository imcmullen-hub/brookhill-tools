# Brookhill Real Estate Group tools

Static pages for nine Utah real estate tools. Each tool lives at its own path and is meant to be embedded in an iframe.

## Paths

- `/new-homeowner-checklist/`
- `/buyer-due-diligence/`
- `/first-time-buyer-assistance/`
- `/seller-net-sheet/`
- `/closing-costs/`
- `/regions-comparison/`
- `/new-construction-toolkit/`
- `/area-quiz/`
- `/repc-deadline-planner/`

The index page lists the tools and is marked noindex.

Live site: https://imcmullen-hub.github.io/brookhill-tools/

## Embed notes

Tool pages send `{type:'brookhill-tool-height', height}` to the parent on load and on resize. Links to brookhillrealestate.kw.com open in the parent window.
