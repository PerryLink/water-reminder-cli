# Contributing

Thank you for your interest in contributing to `water-reminder-cli`.

This project is currently **personally led and actively maintained by PerryLink**, which means community contributions are welcome, but project direction, roadmap decisions, and final merge approval are still primarily handled by the maintainer.

## Project Maintenance Status
- Current status: active personal maintenance
- Community PRs are welcome
- Major architecture changes should be discussed in an Issue first

## How to Report a Bug
When opening an Issue, please include:
- Operating system and Python version
- Exact command you ran
- Expected behavior
- Actual behavior
- Error logs or screenshots if available
- Whether you were using foreground mode or daemon mode

Recommended issue title format:
- `[bug] short summary here`
- `[feature] short summary here`
- `[docs] short summary here`

## Local Development Setup
```bash
git clone https://github.com/PerryLink/water-reminder-cli.git
cd water-reminder-cli
pip install -e .
python -m pytest tests -q
```

If you use Poetry:
```bash
poetry install
poetry run pytest tests -q
```

## Code Style
Please follow these rules before submitting code:
- Follow **PEP 8**
- Keep modules small and readable
- Write clear docstrings for key functions
- Prefer explicit logic over unnecessary abstraction
- Add or update tests for behavior changes

Recommended checks:
```bash
python -m pytest tests -q
black src tests
```

## Pull Request Process
1. Fork the repository
2. Create a feature branch
3. Make your change in small, reviewable commits
4. Add or update tests
5. Ensure formatting and tests pass locally
6. Open a Pull Request with a clear summary

A strong PR should include:
- What changed
- Why it changed
- How it was tested
- Any platform-specific notes

## Notes for Larger Changes
Please open an Issue before sending a large refactor, daemon redesign, database migration, or UX workflow overhaul.

## Community CTA
If you find this project helpful, please give it a ⭐️ Star!
