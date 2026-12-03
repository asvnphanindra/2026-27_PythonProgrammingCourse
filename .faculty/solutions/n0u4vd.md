# Unit 5B Task 2 — Example solution

Demonstrate multiple and multilevel inheritance.

```python
# Example solution: multiple and multilevel inheritance
# Multiple: Employee inherits Person and Job
class Person:
    def __init__(self, name):
        self.name = name


class Job:
    def __init__(self, salary):
        self.salary = salary


class Employee(Person, Job):
    def __init__(self, name, salary):
        Person.__init__(self, name)
        Job.__init__(self, salary)

    def details(self):
        print(self.name, "earns", self.salary)


emp = Employee("Srinivas", 50000)
emp.details()


# Multilevel: Person -> Employee -> Manager
class Person:
    def __init__(self, name):
        self.name = name


class Employee(Person):
    def show_role(self):
        print(self.name, "is an employee")


class Manager(Employee):
    def department(self, dept):
        print(self.name, "manages", dept, "department")


mgr = Manager("Srinivas")
mgr.show_role()
mgr.department("CSE")
```

[Back to hint](../../docs/hints/unit5-object-oriented-programming.md#unit-5b-task-2) · [Back to lab tasks](../../docs/lab-tasks/unit5-object-oriented-programming.md)
