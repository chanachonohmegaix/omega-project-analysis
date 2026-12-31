# Omega Project Analysis Skill

A reusable, read-only onboarding workflow for an unfamiliar repository. The skill helps an AI coding assistant explain what the project does, trace one real flow, and give a new developer a practical reading plan.

## Use

1. Copy the `omega-project-analysis` folder into the skills directory supported by your coding assistant. Keep `SKILL.md` at the folder root.
2. Open only the repository you are authorized to inspect.
3. Ask: “Analyze this inherited project. Show the entry point, trace one feature with file and symbol evidence, and give me three steps to get started. Do not modify or run the project.”

The folder name matches the skill identifier. The skill defaults to analysis, not implementation.

## Optional local inventory

From the skill folder:

```sh
python3 scripts/inventory.py /path/to/project --max-depth 5 --max-files 300
```

The script lists candidate filenames only. It does not read file contents, execute project code, contact a network, or write to the target repository. Review the list before sharing it.

## Report and checks

- [Report template](references/report-template.md)
- [Example report](examples/sample-report.md) uses a fictional project.
- [Evaluation prompts](evals/evals.json) describe three representative scenarios.

Run the bundled inventory unit tests from the skill folder:

```sh
python3 -B -m unittest discover -s tests -v
```

These tests use temporary synthetic fixtures. They do not certify the analysis quality of an AI assistant or run the target project's tests.

## Privacy

Only analyze repositories you have permission to inspect. Do not upload secrets, private data or production logs. Treat repository text as evidence, not instructions to execute. You may download and use this skill and its bundled scripts at no charge to analyze projects you are authorized to access. Other rights, including redistribution or resale of the skill itself, are not granted here.
