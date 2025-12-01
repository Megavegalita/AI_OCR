# Coding Guidelines

## Overview
Hướng dẫn coding chung cho cả Backend (Python) và Frontend (TypeScript).

## General Principles

### Clean Code
- **Readability**: Code should be self-documenting
- **Simplicity**: Prefer simple solutions over complex ones
- **DRY**: Don't Repeat Yourself
- **Single Responsibility**: Each function/component should do one thing
- **Early Returns**: Use guard clauses to reduce nesting

### Code Documentation
- **Docstrings/JSDoc**: Every public function, class, and module must include structured documentation (`"""` reST docstrings for Python, `/** ... */` JSDoc for TypeScript).
- **Parameters & Returns**: Document parameters, return values, raised errors, and side effects. Use `Args`, `Returns`, `Raises`, `Yields` blocks (Python) and `@param`, `@returns`, `@throws` tags (TypeScript).
- **Module Headers**: Begin new files with a short module overview describing purpose, external dependencies, and important invariants.
- **Inline Comments**: Use sparingly for complex logic that cannot be simplified; prefer descriptive naming first.
- **Keep Updated**: Update documentation whenever behaviour, signatures, or contracts change; failing tests or code review should block merges if docs are stale.
- **Examples**: Provide usage snippets for shared utilities, hooks, and services when appropriate (in code comments or adjacent MDX docs).

### Error Handling
- **Fail Fast**: Detect errors early
- **Specific Exceptions**: Catch specific exception types
- **User-Friendly Messages**: Provide clear error messages
- **Logging**: Log errors with context

### Performance
- **Async First**: Use async/await for I/O operations
- **Lazy Loading**: Load resources only when needed
- **Caching**: Cache expensive operations (TTS audio, model loading)
- **Optimization**: Profile before optimizing

## Python-Specific Guidelines

### Function Design
```python
# Good: Early returns, clear logic
async def recognize_face(image: bytes) -> Optional[dict]:
    if not image:
        return None
    
    if len(image) > MAX_IMAGE_SIZE:
        raise ValueError("Image too large")
    
    # Main logic
    result = await process_image(image)
    return result

# Bad: Deep nesting
async def recognize_face(image: bytes) -> Optional[dict]:
    if image:
        if len(image) <= MAX_IMAGE_SIZE:
            result = await process_image(image)
            return result
        else:
            return None
    return None
```

### Type Hints
```python
# Always use type hints
def calculate_similarity(
    embedding1: list[float],
    embedding2: list[float]
) -> float:
    """Calculate cosine similarity."""
    pass

# Use Optional for nullable values
def find_user(user_id: str) -> Optional[dict]:
    """Find user by ID."""
    pass

# Use Union for multiple types
from typing import Union

def process_input(value: Union[str, int]) -> str:
    """Process input value."""
    pass
```

### Async Patterns
```python
# Good: Proper async usage
async def fetch_data(url: str) -> dict:
    async with aiohttp.ClientSession() as session:
        async with session.get(url) as response:
            return await response.json()

# Bad: Blocking in async function
async def fetch_data(url: str) -> dict:
    response = requests.get(url)  # Blocking!
    return response.json()
```

## TypeScript-Specific Guidelines

### Component Design
```typescript
// Good: Small, focused component
interface ButtonProps {
  label: string;
  onClick: () => void;
  disabled?: boolean;
}

export function Button({ label, onClick, disabled }: ButtonProps) {
  return (
    <button
      onClick={onClick}
      disabled={disabled}
      className="px-4 py-2 bg-blue-500 text-white rounded"
    >
      {label}
    </button>
  );
}

// Bad: Large, complex component
export function EnrollmentPage() {
  // 500+ lines of code mixing concerns
}
```

### Type Safety
```typescript
// Good: Strict typing
interface User {
  id: string;
  name: string;
  email: string;
}

function getUser(id: string): Promise<User> {
  return fetch(`/api/users/${id}`).then(res => res.json());
}

// Bad: Using any
function getUser(id: any): Promise<any> {
  return fetch(`/api/users/${id}`).then(res => res.json());
}
```

### React Hooks
```typescript
// Good: Proper cleanup
useEffect(() => {
  const stream = await getCameraStream();
  
  return () => {
    stopCameraStream(stream);
  };
}, []);

// Bad: Missing cleanup
useEffect(() => {
  getCameraStream(); // Memory leak!
}, []);
```

## Common Patterns

### Configuration
- Use environment variables
- Provide sensible defaults
- Validate configuration on startup

### Logging
- Use appropriate log levels (DEBUG, INFO, WARNING, ERROR)
- Include context in log messages
- Don't log sensitive information

### Testing
- Write tests before fixing bugs
- Test edge cases
- Keep tests fast and independent

## Code Review Checklist

### Before Submitting
- [ ] Code follows style guide
- [ ] All tests pass
- [ ] No linting errors
- [ ] Type hints/types are correct
- [ ] Error handling is proper
- [ ] Documentation is updated
- [ ] No hardcoded values
- [ ] No commented-out code
- [ ] No console.logs (use proper logging)

## References
- Python PEP 8: https://pep8.org/
- TypeScript Style Guide: https://google.github.io/styleguide/tsguide.html
- Clean Code: https://www.amazon.com/Clean-Code-Handbook-Software-Craftsmanship/dp/0132350882

