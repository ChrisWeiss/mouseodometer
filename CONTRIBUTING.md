# Contributing to Mouse Odometer

Thank you for your interest in contributing to the Mouse Odometer project! This document provides guidelines for contributing to the project.

## Table of Contents

- [Code of Conduct](#code-of-conduct)
- [Getting Started](#getting-started)
- [Development Setup](#development-setup)
- [Making Changes](#making-changes)
- [Testing](#testing)
- [Submitting Changes](#submitting-changes)
- [Code Style](#code-style)
- [Documentation](#documentation)
- [Issue Reporting](#issue-reporting)

## Code of Conduct

This project follows the [Contributor Covenant](https://www.contributor-covenant.org/) code of conduct. By participating, you are expected to uphold this code.

## Getting Started

### Prerequisites

- Python 3.7 or higher
- Raspberry Pi (for hardware testing)
- Git
- Basic understanding of Python and hardware interfaces

### Development Setup

1. **Fork the Repository**
   ```bash
   # Fork on GitHub, then clone your fork
   git clone https://github.com/yourusername/mouseodometer.git
   cd mouseodometer
   ```

2. **Install Dependencies**
   ```bash
   # Install system dependencies
   sudo apt-get update
   sudo apt-get install -y python3-dev build-essential i2c-tools
   
   # Install Python dependencies
   pip install -r requirements-pi.txt
   ```

3. **Run Setup**
   ```bash
   python3 setup.py
   ```

4. **Test Installation**
   ```bash
   python3 tests/test_runner.py --test test_lcd.py
   ```

## Making Changes

### Branch Strategy

- **main**: Stable, production-ready code
- **develop**: Integration branch for features
- **feature/**: Feature branches (e.g., `feature/new-display-mode`)
- **bugfix/**: Bug fix branches (e.g., `bugfix/lcd-backlight`)
- **hotfix/**: Critical fixes (e.g., `hotfix/security-patch`)

### Creating a Branch

```bash
# Create and switch to a new branch
git checkout -b feature/your-feature-name

# Or for bug fixes
git checkout -b bugfix/issue-description
```

### Commit Messages

Use clear, descriptive commit messages:

```bash
# Good examples
git commit -m "Add support for new LCD display model"
git commit -m "Fix LCD backlight not turning on"
git commit -m "Update documentation for setup process"

# Bad examples
git commit -m "fix"
git commit -m "update stuff"
git commit -m "WIP"
```

### Commit Message Format

```
type(scope): description

[optional body]

[optional footer]
```

**Types:**
- `feat`: New feature
- `fix`: Bug fix
- `docs`: Documentation changes
- `style`: Code style changes (formatting, etc.)
- `refactor`: Code refactoring
- `test`: Adding or updating tests
- `chore`: Maintenance tasks

**Examples:**
```
feat(lcd): add support for 20x4 LCD displays
fix(mouse): resolve device access permission issues
docs(readme): update installation instructions
test(lcd): add comprehensive LCD hardware tests
```

## Testing

### Running Tests

```bash
# Run all tests
python3 tests/test_runner.py --all

# Run specific category
python3 tests/test_runner.py --category hardware

# Run specific test
python3 tests/test_runner.py --test test_lcd.py

# Interactive test selection
python3 tests/test_runner.py --interactive
```

### Test Categories

- **hardware**: LCD, buttons, GPIO, I2C tests
- **device**: Mouse access, permissions, event processing
- **performance**: Speed optimization, FPS measurement
- **integration**: Complete system functionality
- **diagnostic**: Hardware and system diagnostics

### Writing Tests

1. **Create test file** in `tests/` directory
2. **Follow naming convention**: `test_*.py`
3. **Add to test runner** in `test_runner.py`
4. **Include proper error handling**
5. **Add documentation** for test purpose

**Example test structure:**
```python
#!/usr/bin/env python3
"""
Test script for [feature description]
"""

import sys
import time
import traceback

def test_feature():
    """Test [feature] functionality"""
    try:
        # Test implementation
        print("Testing [feature]...")
        
        # Test logic here
        
        print("✅ [Feature] test passed")
        return True
        
    except Exception as e:
        print(f"❌ [Feature] test failed: {e}")
        traceback.print_exc()
        return False

if __name__ == "__main__":
    success = test_feature()
    sys.exit(0 if success else 1)
```

### Hardware Testing

For hardware-related changes:

1. **Test on actual Raspberry Pi**
2. **Verify LCD functionality**
3. **Test mouse input**
4. **Check GPIO connections**
5. **Validate I2C communication**

## Submitting Changes

### Pull Request Process

1. **Ensure tests pass**
   ```bash
   python3 tests/test_runner.py --all
   ```

2. **Update documentation** if needed

3. **Create pull request**
   - Clear title and description
   - Reference related issues
   - Include test results
   - Add screenshots for UI changes

4. **Respond to feedback**
   - Address review comments
   - Update code as needed
   - Re-test if changes made

### Pull Request Template

```markdown
## Description
Brief description of changes

## Type of Change
- [ ] Bug fix
- [ ] New feature
- [ ] Documentation update
- [ ] Performance improvement
- [ ] Code refactoring

## Testing
- [ ] All tests pass
- [ ] Hardware tested (if applicable)
- [ ] Documentation updated

## Checklist
- [ ] Code follows style guidelines
- [ ] Self-review completed
- [ ] Tests added/updated
- [ ] Documentation updated
- [ ] No breaking changes (or documented)

## Related Issues
Fixes #(issue number)
```

## Code Style

### Python Style

- **PEP 8**: Follow Python PEP 8 style guide
- **Line Length**: Maximum 127 characters
- **Imports**: Group and sort imports
- **Naming**: Use descriptive variable names
- **Comments**: Document complex logic

### Code Formatting

```bash
# Install formatting tools
pip install black flake8

# Format code
black *.py

# Check style
flake8 *.py
```

### Documentation Style

- **Docstrings**: Use Google-style docstrings
- **Comments**: Explain why, not what
- **README**: Keep updated with changes
- **Examples**: Include usage examples

## Documentation

### Updating Documentation

When making changes that affect:

- **User functionality**: Update `README.md`
- **Technical details**: Update `ARCHITECTURE.md`
- **Setup process**: Update setup instructions
- **Configuration**: Update `config.json` examples
- **Testing**: Update test documentation

### Documentation Standards

- **Clear and concise**: Easy to understand
- **Complete**: Cover all functionality
- **Accurate**: Match current implementation
- **Examples**: Include practical examples
- **Screenshots**: For UI changes

## Issue Reporting

### Before Creating an Issue

1. **Check existing issues** for similar problems
2. **Search documentation** for solutions
3. **Run diagnostic tests**:
   ```bash
   python3 tests/test_runner.py --test diagnose_hardware.py
   ```

### Creating Issues

**Bug Reports:**
- Clear description of the problem
- Steps to reproduce
- Expected vs. actual behavior
- System information (Pi model, OS version)
- Error messages and logs

**Feature Requests:**
- Clear description of the feature
- Use case and benefits
- Implementation suggestions (if any)
- Priority level

**Issue Template:**
```markdown
## Description
[Clear description of the issue]

## Steps to Reproduce
1. [Step 1]
2. [Step 2]
3. [Step 3]

## Expected Behavior
[What should happen]

## Actual Behavior
[What actually happens]

## System Information
- Raspberry Pi Model: [e.g., Pi 4B]
- OS Version: [e.g., Raspbian Bullseye]
- Python Version: [e.g., 3.9.2]
- Mouse Odometer Version: [e.g., 1.0.0]

## Additional Context
[Any other relevant information]
```

## Development Guidelines

### Hardware Development

- **Test on real hardware**: Don't rely on simulation
- **Handle errors gracefully**: Hardware can fail
- **Document hardware requirements**: Clear setup instructions
- **Provide diagnostics**: Help users troubleshoot

### Software Development

- **Follow existing patterns**: Maintain consistency
- **Add error handling**: Robust error recovery
- **Optimize performance**: Consider Pi limitations
- **Test thoroughly**: Multiple scenarios

### Configuration Changes

- **Backward compatibility**: Don't break existing configs
- **Clear defaults**: Sensible default values
- **Documentation**: Update config examples
- **Migration**: Provide upgrade path if needed

## Getting Help

### Resources

- **Documentation**: Check README.md and ARCHITECTURE.md
- **Issues**: Search existing GitHub issues
- **Discussions**: Use GitHub Discussions for questions
- **Code**: Review existing code for examples

### Contact

- **GitHub Issues**: For bug reports and feature requests
- **GitHub Discussions**: For questions and general discussion
- **Email**: [Contact information if available]

## Recognition

Contributors will be recognized in:
- **README.md**: Contributor list
- **CHANGELOG.md**: Contribution acknowledgments
- **GitHub**: Contributor statistics

Thank you for contributing to the Mouse Odometer project!
