# Contributing to Legal Contract Analyzer

Thank you for your interest in contributing! This document provides guidelines for contributing to the project.

## Getting Started

1. Fork the repository
2. Clone your fork:
```bash
git clone https://github.com/YOUR_USERNAME/AI-Based-Legal-Contract-Analyzer.git
```

3. Create a branch for your feature:
```bash
git checkout -b feature/your-feature-name
```

4. Set up development environment:
```bash
# Backend
cd backend
python -m venv venv
source venv/bin/activate
pip install -r requirements.txt
pip install -r requirements-dev.txt

# Frontend
cd frontend
npm install
```

## Development Workflow

### Backend Development

1. Make your changes
2. Run tests:
```bash
pytest
```

3. Run linters:
```bash
black app/
flake8 app/
mypy app/
```

4. Ensure all tests pass

### Frontend Development

1. Make your changes
2. Run the development server:
```bash
npm start
```

3. Test your changes
4. Build for production:
```bash
npm run build
```

## Code Style

### Python (Backend)
- Follow PEP 8
- Use Black for formatting
- Use type hints
- Write docstrings for all functions
- Maximum line length: 100 characters

### TypeScript/React (Frontend)
- Follow Airbnb style guide
- Use functional components with hooks
- Use TypeScript for type safety
- Write clear component names

## Testing

### Backend Tests

Write tests for new features:
```python
def test_new_feature():
    """Test description"""
    # Test implementation
    assert expected == actual
```

Run tests:
```bash
pytest
pytest --cov=app  # With coverage
```

### Frontend Tests

Write tests using Jest and React Testing Library.

## Pull Request Process

1. Update documentation for any user-facing changes
2. Add tests for new features
3. Ensure all tests pass
4. Update CHANGELOG.md
5. Submit pull request with clear description

### PR Title Format
```
[Feature] Add clause comparison tool
[Fix] Correct risk scoring calculation
[Docs] Update installation instructions
```

### PR Description Template
```markdown
## Description
Brief description of changes

## Type of Change
- [ ] Bug fix
- [ ] New feature
- [ ] Documentation update
- [ ] Performance improvement

## Testing
How was this tested?

## Checklist
- [ ] Tests added/updated
- [ ] Documentation updated
- [ ] Code follows style guidelines
- [ ] All tests pass
```

## Areas for Contribution

### High Priority
- Additional compliance frameworks (SOX, PCI-DSS)
- Multi-language support
- Performance optimizations
- Enhanced UI/UX

### Medium Priority
- Additional ML models for clause classification
- Export to Word with annotations
- Email notifications
- Advanced search with filters

### Documentation
- Tutorial videos
- API examples
- Deployment guides for cloud providers

## Questions?

Open an issue or join our discussions.

## License

By contributing, you agree that your contributions will be licensed under the MIT License.
