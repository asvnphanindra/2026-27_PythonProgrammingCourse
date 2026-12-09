# Unit 5C Task 3 — Example solution

Create a custom package with multiple modules.

**Package layout:**

```text
shapes/
  __init__.py
  circle.py
  rectangle.py
```

**`shapes/circle.py`:**

```python
def area(radius):
    return 3.14 * radius * radius
```

**`shapes/rectangle.py`:**

```python
def area(length, width):
    return length * width
```

**`shapes/__init__.py`:** (can be empty)

**Main file** `Unit-5C_Task-3_Custom_Package.py`:

```python
# Example solution: custom package with multiple modules
from shapes import circle as circle_area
from shapes import rectangle as rectangle_area

c_area = circle_area.area(5)
r_area = rectangle_area.area(3, 5)

print("Circle Area:", c_area)
print("Rectangle Area:", r_area)
```

[Back to hint](../../docs/hints/unit5-object-oriented-programming.md#unit-5c-task-3) · [Back to lab tasks](../../docs/lab-tasks/unit5-object-oriented-programming.md)
