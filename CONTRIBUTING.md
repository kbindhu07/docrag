# Contributing Guidelines

## Welcome!

We appreciate your interest in contributing to DocRAG. This document provides guidelines for contributing.

## Getting Started

1. Fork the repository
2. Clone your fork: `git clone https://github.com/yourusername/docrag.git`
3. Create a feature branch: `git checkout -b feature/your-feature-name`
4. Make your changes
5. Write/update tests
6. Submit a pull request

## Development Setup

```bash
# Create virtual environment
python -m venv venv
source venv/bin/activate

# Install development dependencies
pip install -r requirements.txt
pip install pytest pytest-cov black flake8

# Run tests
pytest

# Run linter
flake8 src/

# Format code
black src/
```

## Code Style

- Follow PEP 8
- Use type hints for function signatures
- Write docstrings for all modules, classes, and functions
- Use meaningful variable names
- Keep functions focused and small

## Testing Requirements

- Write tests for new features
- Maintain >80% code coverage
- All tests must pass before submission

```bash
pytest --cov=src tests/
```

## Commit Messages

- Use clear, descriptive commit messages
- Start with verb: "Add", "Fix", "Update", "Remove"
- Example: "Add semantic search filtering by metadata"

## Pull Request Process

1. Update README.md if needed
2. Add tests for new functionality
3. Ensure all tests pass
4. Request review from maintainers
5. Address feedback and re-request review

## Areas for Contribution

### High Priority
- [ ] Real Endee API integration
- [ ] Web UI dashboard
- [ ] Docker containerization
- [ ] Advanced metadata filtering

### Medium Priority
- [ ] Additional LLM providers (Claude, Llama)
- [ ] Batch API endpoints
- [ ] Advanced caching
- [ ] Performance benchmarks

### Nice to Have
- [ ] GraphQL API
- [ ] WebSocket support
- [ ] Migration tools
- [ ] Additional examples

## Reporting Issues

- Check existing issues first
- Provide clear description
- Include error messages and logs
- Share minimal reproduction example

## Questions?

Open a discussion or issue on GitHub!

---

Thank you for contributing to DocRAG! 🎉
