# user_mgmt.py
from dataclasses import dataclass, asdict
from pathlib import Path
import json, re
DB = Path(__file__).with_name("users.json")


@dataclass
class User:
    name: str
    email: str
    role: str = "member"
    def clean(self):
        if len(self.name.strip()) < 2: raise ValueError("Bad name")
        if not re.match(r"^[\w\.-]+@[\w\.-]+\.\w+$", self.email): raise ValueError("Bad email")
        if self.role not in {"member","staff","admin"}: raise ValueError("Bad role")

class UserManager:
    def __init__(self):
        self.users = {}
        if DB.exists():
            for u in json.loads(DB.read_text()):
                self.users[u["email"].lower()] = User(**u)
    def save(self): DB.write_text(json.dumps([asdict(u) for u in self.users.values()], indent=2))
    
    def create(self, name, email, role="member"):
        u = User(name, email.lower(), role); u.clean()
        if u.email in self.users: raise ValueError("Exists")
        self.users[u.email] = u; self.save(); return u
    def get(self, email): return self.users.get(email.lower())
    def list(self): return sorted(self.users.values(), key=lambda u:(u.role,u.name))
    def update(self, email, **kw):
        u = self.get(email); 
        if not u: raise ValueError("Not found")
        u.name = kw.get("name", u.name); u.role = kw.get("role", u.role); u.clean()
        self.users[u.email] = u; self.save(); return u
    def delete(self, email):
        if email.lower() not in self.users: raise ValueError("Not found")
        self.users.pop(email.lower()); self.save()

def main():
    m = UserManager()
    MENU = "1)Create  2)List  3)Get  4)Update  5)Delete  6)Quit\n> "
    while True:
        c = input(MENU).strip()
        try:
            if c=="1":
                print(m.create(input("Name: "), input("Email: "), input("Role[m/staff/admin]: ") or "member"))
            elif c=="2":
                if not m.list(): print("No users")
                else:
                    for u in m.list(): print(f"- {u.name} <{u.email}> [{u.role}]")
            elif c=="3": print(m.get(input("Email: ")) or "Not found")
            elif c=="4":
                email = input("Email: ")
                print(m.update(email, name=(n:=input("New name(blank skip): ").strip()) or None,
                               role=(r:=input("New role(blank skip): ").strip()) or None))
            elif c=="5": m.delete(input("Email: ")); print("Deleted")
            elif c=="6": break
            else: print("Pick 1-6")
        except Exception as e: print("Error:", e)

if __name__ == "__main__": main()

