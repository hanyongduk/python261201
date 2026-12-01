"""사람, 관리자, 직원 정보를 만들고 확인하는 예제예요.

Person은 사람의 번호와 이름을 기억해요.
Manager와 Employee는 Person의 정보를 물려받고 자기만의 정보도 하나씩 더 가져요.
아래 테스트들은 이 정보들이 잘 저장되고 화면에 잘 나오는지 확인해요.
"""

from contextlib import redirect_stdout
from io import StringIO
import unittest


def __testFunction():
    print("모듈 내부에서만 사용")


def intersection(listX, listY):
    result = []
    for x in listX:
        if x in listY:
            result.append(x)
    return result

def union(*tp):
    result = []
    for item in tp:
        for x in item:
            if not x in result:
                result.append(x)
    return result


class Person:
    """번호와 이름을 가진 사람을 나타내요."""

    def __init__(self, id, name):
        """새 사람을 만들고 번호와 이름을 기억해요.

        Args:
            id: 이 사람을 구별하는 번호예요.
            name: 이 사람의 이름이에요.
        """
        self.id = id
        self.name = name

    def printInfo(self):
        """사람의 번호와 이름을 한 줄씩 화면에 보여줘요."""
        print(f"ID: {self.id}")
        print(f"Name: {self.name}")


class Manager(Person):
    """사람의 정보에 직책을 더한 관리자예요."""

    def __init__(self, id, name, title):
        """번호, 이름, 직책을 가진 관리자를 만들어요.

        먼저 부모인 Person에게 번호와 이름을 맡기고,
        관리자의 직책은 title에 따로 기억해요.

        Args:
            id: 관리자의 번호예요.
            name: 관리자의 이름이에요.
            title: 관리자가 맡은 직책이에요.
        """
        super().__init__(id, name)
        self.title = title

    def printInfo(self):
        """사람의 번호와 이름, 관리자의 직책을 차례로 보여줘요."""
        super().printInfo()
        print(f"Title: {self.title}")


class Employee(Person):
    """사람의 정보에 잘하는 일을 더한 직원이에요."""

    def __init__(self, id, name, skill):
        """번호, 이름, 기술을 가진 직원을 만들어요.

        먼저 부모인 Person에게 번호와 이름을 맡기고,
        직원이 잘하는 일은 skill에 따로 기억해요.

        Args:
            id: 직원의 번호예요.
            name: 직원의 이름이에요.
            skill: 직원이 잘하는 일이에요.
        """
        super().__init__(id, name)
        self.skill = skill

    def printInfo(self):
        """사람의 번호와 이름, 직원이 잘하는 일을 차례로 보여줘요."""
        super().printInfo()
        print(f"Skill: {self.skill}")


class PersonTests(unittest.TestCase):
    """Person이 정보를 잘 기억하고 보여주는지 확인해요."""

    def test_person_stores_id(self):
        """Person이 받은 번호를 그대로 기억하는지 살펴봐요."""
        self.assertEqual(Person(1, "Alice").id, 1)

    def test_person_stores_name(self):
        """Person이 받은 이름을 그대로 기억하는지 살펴봐요."""
        self.assertEqual(Person(1, "Alice").name, "Alice")

    def test_person_prints_id_and_name(self):
        """Person이 번호와 이름을 정해진 순서로 보여주는지 살펴봐요."""
        output = StringIO()
        with redirect_stdout(output):
            Person(1, "Alice").printInfo()
        self.assertEqual(output.getvalue(), "ID: 1\nName: Alice\n")


class ManagerTests(unittest.TestCase):
    """Manager가 사람 정보와 직책을 잘 다루는지 확인해요."""

    def test_manager_stores_inherited_fields(self):
        """Manager가 Person에게서 받은 번호와 이름을 기억하는지 살펴봐요."""
        manager = Manager(2, "Bob", "Director")
        self.assertEqual((manager.id, manager.name), (2, "Bob"))

    def test_manager_stores_title(self):
        """Manager가 자기 직책도 따로 기억하는지 살펴봐요."""
        self.assertEqual(Manager(2, "Bob", "Director").title, "Director")

    def test_manager_prints_all_fields(self):
        """Manager가 번호, 이름, 직책을 모두 보여주는지 살펴봐요."""
        output = StringIO()
        with redirect_stdout(output):
            Manager(2, "Bob", "Director").printInfo()
        self.assertEqual(
            output.getvalue(),
            "ID: 2\nName: Bob\nTitle: Director\n",
        )


class EmployeeTests(unittest.TestCase):
    """Employee가 사람 정보와 기술을 잘 다루는지 확인해요."""

    def test_employee_stores_inherited_fields(self):
        """Employee가 Person에게서 받은 번호와 이름을 기억하는지 살펴봐요."""
        employee = Employee(3, "Carol", "Python")
        self.assertEqual((employee.id, employee.name), (3, "Carol"))

    def test_employee_stores_skill(self):
        """Employee가 자기 기술도 따로 기억하는지 살펴봐요."""
        self.assertEqual(Employee(3, "Carol", "Python").skill, "Python")

    def test_employee_prints_all_fields(self):
        """Employee가 번호, 이름, 기술을 모두 보여주는지 살펴봐요."""
        output = StringIO()
        with redirect_stdout(output):
            Employee(3, "Carol", "Python").printInfo()
        self.assertEqual(
            output.getvalue(),
            "ID: 3\nName: Carol\nSkill: Python\n",
        )

    def test_manager_and_employee_inherit_person(self):
        """Manager와 Employee가 모두 Person의 한 종류인지 살펴봐요."""
        self.assertIsInstance(Manager(2, "Bob", "Director"), Person)
        self.assertIsInstance(Employee(3, "Carol", "Python"), Person)


if __name__ == "__main__":
    unittest.main()

