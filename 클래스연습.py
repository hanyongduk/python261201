class Person:
    def __init__(self): 
        self.name = "default name"

    def printInfo(self):
        print(f"My Name is {self.name}")

p1 = Person()
p1.name = "홍길동"

p1.printInfo()

p2 = Person()

p2.printInfo()
