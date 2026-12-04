# Unit 5B Task 3 — Example solution

Demonstrate method overriding using inheritance.

```python
# Example solution: method overriding
class Shape:
    def area(self):
        print("Undefined")


class Square(Shape):
    def __init__(self, side):
        self.side = side

    def area(self):
        print("Square:", self.side * self.side)


s1 = Shape()
s2 = Square(4)
s1.area()
s2.area()
```

[Back to hint](../../docs/hints/unit5-object-oriented-programming.md#unit-5b-task-3) · [Back to lab tasks](../../docs/lab-tasks/unit5-object-oriented-programming.md)
