# q2_slowgram.py

class Person:
    def __init__(self, name: str, privacy: str, biography: str):
        self._name = name
        self._privacy = privacy
        self._bio = biography

    def __hash__(self) -> int:
        return hash(self._name.lower())

    def __eq__(self, other) -> bool:
        return isinstance(other, Person) and self._name.lower() == other._name.lower()

    def getName(self) -> str:
        return self._name

    def getPrivacy(self) -> str:
        return self._privacy

    def getBiography(self) -> str:
        return self._bio


class UDGraph:
    """Unweighted directed graph with adjacency lists."""
    def __init__(self):
        self.graph = {}  # vertex -> [outgoing neighbors]

    def add_vertex(self, vertex):
        if vertex not in self.graph:
            self.graph[vertex] = []

    def add_edge(self, start, end):
        if start in self.graph and end in self.graph:
            self.graph[start].append(end)
        else:
            print("One or both vertices not found.")

    def outgoing(self, v):
        return list(self.graph.get(v, []))

    def incoming(self, v):
        res = []
        for u, nbrs in self.graph.items():
            if v in nbrs:
                res.append(u)
        return res


class SlowGram:
    def __init__(self):
        self.my_graph = UDGraph()
        self._people = []  # keep add-order for numbering 1..N

    # public APIs
    def add_new_profile(self, name: str, privacy: str, biography: str) -> Person:
        person = Person(name, privacy, biography)
        self._people.append(person)
        self.my_graph.add_vertex(person)
        return person

    def add_follow(self, follower: Person, followee: Person) -> None:
        self.my_graph.add_edge(follower, followee)


    def _banner_welcome(self):
        print("================================================")
        print("Welcome to Slow Gram, Your New Social Media App ")
        print("================================================")

    def _print_name_list_block(self, title: str):
        print("================================================")
        print(title)
        print("================================================")
        for idx, p in enumerate(self._people, start=1):
            print(f"{idx}.) {p.getName()}")

    def _select_index(self, prompt: str) -> int | None:
        try:
            idx = int(input(prompt).strip())
            if 1 <= idx <= len(self._people):
                return idx
        except Exception:
            pass
        print("Invalid selection.")
        return None

    # menu actions
    def menu_view_all_names(self):
        print()
        self._print_name_list_block("View all profile names")

    def display_profile(self, idx: int):
        person = self._people[idx - 1]
        print()
        print("====================================")
        print("View Details for Any Profile:")
        print("====================================")
        print(f"Name: {person.getName()}")
        # As required, ignore privacy for this view
        print(f"Biography: {person.getBiography()}")

    def display_followers(self, idx: int):
        target = self._people[idx - 1]
        followers = self.my_graph.incoming(target)
        print()
        print("====================================")
        print("View Followers for Any Profile")
        print("====================================")
        print("Follower List:")
        if not followers:
            print("(none)")
        else:
            for p in followers:
                print(f"- {p.getName()}")

    def display_followings(self, idx: int):
        who = self._people[idx - 1]
        followings = self.my_graph.outgoing(who)
        print()
        print("====================================")
        print("View Followed Accounts for Any Profile")
        print("====================================")
        print("Following List:")
        if not followings:
            print("(none)")
        else:
            for p in followings:
                print(f"- {p.getName()}")

    # optional: add profile
    def add_profile_via_input(self):
        print()
        print("====================================")
        print("Add a New Profile")
        print("====================================")
        name = input("Name: ").strip()
        privacy = input("Privacy (U/P): ").strip().upper()
        if privacy not in ("U", "P"):
            privacy = "U"
        biography = input("Biography: ").strip()
        if not name:
            print("Invalid name.")
            return
        self.add_new_profile(name, privacy, biography)
        print("Profile added.")

    # main loop
    def run(self):
        self._banner_welcome()
        while True:
            print("\nMain Menu:")
            print("1) View all profile names")
            print("2) View Details for Any Profile")
            print("3) View Followers for Any Profile")
            print("4) View Followed Accounts for Any Profile")
            print("5) Add a New Profile")
            print("0) Exit")
            choice = input("Enter your choice (1 - 5): ").strip()

            if choice == "1":
                self.menu_view_all_names()

            elif choice == "2":
                print()
                self._print_name_list_block("View Details for Any Profile:")
                idx = self._select_index(f"Select whose profile to view (1 - {len(self._people)}): ")
                if idx:
                    self.display_profile(idx)

            elif choice == "3":
                print()
                self._print_name_list_block("View Followers for Any Profile")
                idx = self._select_index(f"Select whose profile to view followers (1 - {len(self._people)}): ")
                if idx:
                    self.display_followers(idx)

            elif choice == "4":
                print()
                self._print_name_list_block("View Followed Accounts for Any Profile")
                idx = self._select_index(f"Select whose profile to view followings (1 - {len(self._people)}): ")
                if idx:
                    self.display_followings(idx)

            elif choice == "5":
                self.add_profile_via_input()

            elif choice == "0":
                print("Bye!")
                break
            else:
                print("Invalid option. Try again.")


def main():
    gram = SlowGram()

    # initial five profiles
    karen  = gram.add_new_profile("Karen",  "U", "Just an ordinary woman")
    susy   = gram.add_new_profile("Susy",   "U", "Just a normal person")
    brian  = gram.add_new_profile("Brian",  "U", "Just an ordinary teenager")
    calvin = gram.add_new_profile("Calvin", "U", "Just an ordinary man")
    elon   = gram.add_new_profile("Elon",   "U", "Just a hardworking man")

    # edges to mirror the expected lists
    gram.add_follow(brian, karen)  # Brian -> Karen
    gram.add_follow(elon,  karen)  # Elon  -> Karen

    gram.add_follow(karen, susy)   # Karen -> Susy
    gram.add_follow(karen, brian)  # Karen -> Brian
    gram.add_follow(karen, elon)   # Karen -> Elon
    gram.add_follow(elon,  calvin) # Elon  -> Calvin

    gram.run()


if __name__ == "__main__":
    main()
