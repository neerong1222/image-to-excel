# Contributing Guide

Contributions are welcome! Please follow these guidelines.

## Getting Started

1. Fork the repository
2. Create a feature branch: `git checkout -b feature/amazing-feature`
3. Make your changes
4. Write tests
5. Commit: `git commit -m 'Add amazing feature'`
6. Push: `git push origin feature/amazing-feature`
7. Open a Pull Request

## Development Setup

Follow the [QUICKSTART.md](QUICKSTART.md) guide.

## Code Style

### Python
- Follow PEP 8
- Use type hints
- Docstrings for functions

### JavaScript/TypeScript
- Use ESLint configuration
- Follow Prettier formatting
- Document React components

## Testing

### Backend Tests
```bash
pytest tests/ -v --cov=backend
```

### Frontend Tests
```bash
npm run build
```

## Commit Messages

- Use clear, descriptive messages
- Start with verb (Add, Fix, Update, Remove)
- Example: "Add table detection feature"

## Pull Request Process

1. Update README if needed
2. Add tests for new features
3. Ensure all tests pass
4. Update CHANGELOG.md
5. Request review from maintainers

## Reporting Issues

Include:
- Description
- Steps to reproduce
- Expected vs actual behavior
- Screenshots if applicable
- Environment info

## License

By contributing, you agree that your contributions will be licensed under MIT License.

---

Thank you for contributing! 🎉
