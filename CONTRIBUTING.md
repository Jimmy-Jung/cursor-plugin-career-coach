# Contributing to Career Coach Plugin

Thank you for your interest in contributing to the Career Coach plugin!

## How to Contribute

### Reporting Issues

If you find a bug or have a feature request:

1. Check existing issues to avoid duplicates
2. Create a new issue with:
   - Clear description of the problem/feature
   - Steps to reproduce (for bugs)
   - Expected vs. actual behavior
   - Environment details (OS, Python version, etc.)

### Submitting Pull Requests

1. Fork the repository
2. Create a feature branch: `git checkout -b feature/your-feature-name`
3. Make your changes
4. Test thoroughly:
   - Run `python3 skills/career-coach/scripts/smoke_test.py`
   - Test with actual interview workflow
   - Verify document generation quality
5. Commit with clear messages
6. Push to your fork
7. Create a Pull Request with:
   - Description of changes
   - Motivation/use case
   - Test results

## Development Guidelines

### Code Style

- Follow PEP 8 for Python code
- Use type hints where appropriate
- Add docstrings to functions and classes
- Keep functions focused and single-purpose

### Project Structure

- **Skills**: Interview logic and workflow in `skills/career-coach/`
- **Scripts**: Python utilities in `skills/career-coach/scripts/`
- **Templates**: Document templates in `skills/career-coach/templates/`
- **References**: Archetype patterns and tone guides in `skills/career-coach/references/`
- **Agents**: AI agent definitions in `agents/`

### Path Management

Always use `storage_paths.py` functions for file paths:

```python
from storage_paths import get_state_dir, get_output_dir

state_dir = get_state_dir()  # NOT hardcoded paths
output_dir = get_output_dir()
```

### Testing

Run tests before submitting:

```bash
# Smoke test
python3 skills/career-coach/scripts/smoke_test.py

# Layout validation
python3 skills/career-coach/scripts/validate_skill_layout.py

# Full workflow test (manual)
python3 skills/career-coach/scripts/init_session.py "Test User" "Test Company"
python3 skills/career-coach/scripts/interview_runner.py next <session-id>
```

## Areas for Contribution

### High Priority

- [ ] English language interview playbook
- [ ] Additional document templates (European CV, academic CV)
- [ ] Enhanced archetype detection algorithms
- [ ] Job description parser improvements

### Medium Priority

- [ ] Web UI for session management
- [ ] Resume/cover letter preview in browser
- [ ] Export to PDF/DOCX
- [ ] Integration with job boards

### Low Priority

- [ ] Analytics for interview completion rates
- [ ] A/B testing different question phrasings
- [ ] Machine learning for archetype refinement

## Code of Conduct

- Be respectful and constructive
- Focus on the issue, not the person
- Accept feedback gracefully
- Help others learn and grow

## Questions?

Open a discussion on GitHub or reach out to the maintainer.

Thank you for helping make Career Coach better!
