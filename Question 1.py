from __future__ import annotations
from dataclasses import dataclass
from typing import Optional, Iterable, Tuple, Any, List
import time, random, string, sys


# ----------------------------
# Data Model: Baby shop product (Q1-2)
# ----------------------------
@dataclass
class Product:
    sku: str        # unique key used as hash-table key (e.g., "SKU001")
    name: str
    category: str
    price: float
    stock: int

    def __str__(self) -> str:
        return (f"Product(sku={self.sku}, name={self.name}, "
                f"category={self.category}, price={self.price:.2f}, "
                f"stock={self.stock})")


# ------------------------------------
# Hash Table (Separate Chaining) — Q1-1
# Bucket structure: singly linked list
# ------------------------------------
class Node:
    __slots__ = ("key", "value", "next")

    def __init__(self, key: str, value: Product, next: Optional['Node'] = None) -> None:
        self.key = key
        self.value = value
        self.next = next


class HashTable:
    def __init__(self, capacity: int = 17) -> None:
        # prime-like capacity helps reduce collisions
        self._capacity = max(3, int(capacity))
        self._buckets: List[Optional[Node]] = [None] * self._capacity
        self._size = 0

    def _index(self, key: str) -> int:
        return hash(key) % self._capacity

    def insert(self, key: str, value: Product) -> None:
        idx = self._index(key)
        head = self._buckets[idx]
        cur = head
        # update if key exists
        while cur:
            if cur.key == key:
                cur.value = value
                return
            cur = cur.next
        # head insertion (O(1))
        self._buckets[idx] = Node(key, value, head)
        self._size += 1

    def get(self, key: str) -> Optional[Product]:
        idx = self._index(key)
        cur = self._buckets[idx]
        while cur:
            if cur.key == key:
                return cur.value
            cur = cur.next
        return None

    def delete(self, key: str) -> bool:
        idx = self._index(key)
        cur = self._buckets[idx]
        prev: Optional[Node] = None
        while cur:
            if cur.key == key:
                if prev is None:
                    self._buckets[idx] = cur.next
                else:
                    prev.next = cur.next
                self._size -= 1
                return True
            prev, cur = cur, cur.next
        return False

    def items(self) -> Iterable[Tuple[str, Product]]:
        for head in self._buckets:
            cur = head
            while cur:
                yield (cur.key, cur.value)
                cur = cur.next


# ------------------------------------
# Local storage + CLI — Q1-2 / Q1-3
# Built-in performance experiment — Q1-4
# ------------------------------------
class InventorySystem:
    def __init__(self, capacity: int = 23) -> None:
        self.table = HashTable(capacity=capacity)
        self.array: List[Product] = []   # for array baseline

    def preload(self) -> None:
        # sample baby shop products
        samples = [
            Product("SKU001", "Pampers Diaper S", "Diaper", 32.90, 120),
            Product("SKU002", "Pampers Diaper M", "Diaper", 35.50, 85),
            Product("SKU003", "Huggies Wipes 80s", "Wipes", 9.90, 200),
            Product("SKU004", "Philips Avent Bottle 240ml", "Bottle", 49.00, 40),
            Product("SKU005", "Pigeon Nipple Medium", "Bottle", 18.50, 60),
            Product("SKU006", "Mustela Baby Shampoo", "Shampoo", 42.00, 30),
            Product("SKU007", "Sudocrem 125g", "Cream", 29.90, 25),
            Product("SKU008", "Baby Stroller Lite", "Stroller", 299.00, 10),
        ]
        for p in samples:
            self.table.insert(p.sku, p)
            self.array.append(p)

    # required: insert + search; optional: edit/delete
    def insert_product(self, p: Product) -> None:
        self.table.insert(p.sku, p)
        # keep array in sync
        self.array = [x for x in self.array if x.sku != p.sku]
        self.array.append(p)

    def search_product(self, sku: str) -> Optional[Product]:
        return self.table.get(sku)

    # Flexible search: full SKU or trailing digits
    def search_flexible(self, token: str) -> List[Product]:
        """
        - If full key (e.g., 'SKU001'), do exact lookup in the hash table.
        - If only digits (e.g., '001') or 'SKU' + digits (e.g., 'sku001'),
          do a suffix match and return all matches.
        """
        t = (token or "").strip().upper()
        if not t:
            return []

        # 1) exact
        p = self.table.get(t)
        if p is not None:
            return [p]

        # 2) suffix
        suffix = t[3:] if t.startswith("SKU") else t
        if suffix.isdigit():
            results: List[Product] = []
            for key, prod in self.table.items():
                if key.upper().endswith(suffix):
                    results.append(prod)
            return results

        return []

    # optional
    def edit_product(self, sku: str, **changes: Any) -> bool:
        p = self.table.get(sku)
        if not p:
            return False
        for k, v in changes.items():
            if hasattr(p, k):
                setattr(p, k, v)
        for i, x in enumerate(self.array):
            if x.sku == sku:
                self.array[i] = p
                break
        return True

    # optional
    def delete_product(self, sku: str) -> bool:
        ok = self.table.delete(sku)
        if ok:
            self.array = [x for x in self.array if x.sku != sku]
        return ok

    def list_products(self) -> List[Product]:
        return [v for _, v in self.table.items()]

    # linear scan for array baseline
    def _linear_search(self, arr: List[Product], sku: str) -> Optional[Product]:
        for p in arr:
            if p.sku == sku:
                return p
        return None

    # performance experiment (HashTable vs 1D array)
    def performance_experiment(self, n: int = 20000, lookups: int = 5000, seed: int = 42) -> dict:
        rng = random.Random(seed)

        # isolated structures for fairness
        ht = HashTable(capacity=32749)
        arr: List[Product] = []

        def rand_sku() -> str:
            tail = "".join(rng.choices(string.ascii_uppercase + string.digits, k=8))
            return "SKU" + tail

        # generate dataset
        keys = [rand_sku() for _ in range(n)]
        products = [
            Product(keys[i], f"Item {i}", "Mixed",
                    price=round(rng.uniform(5.0, 500.0), 2),
                    stock=rng.randint(1, 200))
            for i in range(n)
        ]

        # insert into both
        for p in products:
            ht.insert(p.sku, p)
            arr.append(p)

        # build queries (half hit, half miss)
        existing = rng.sample(keys, k=min(lookups // 2, len(keys)))
        missing = [rand_sku() for _ in range(lookups - len(existing))]
        qs = existing + missing
        rng.shuffle(qs)

        # time: hash table
        t1 = time.perf_counter()
        hit_hash = sum(1 for k in qs if ht.get(k) is not None)
        t2 = time.perf_counter()

        # time: 1D array (linear)
        t3 = time.perf_counter()
        hit_arr = sum(1 for k in qs if self._linear_search(arr, k) is not None)
        t4 = time.perf_counter()

        return {
            "dataset_size": n,
            "lookup_count": len(qs),
            "hash_total_ms": (t2 - t1) * 1000.0,
            "array_total_ms": (t4 - t3) * 1000.0,
            "hash_avg_us": (t2 - t1) * 1e6 / len(qs),
            "array_avg_us": (t4 - t3) * 1e6 / len(qs),
            "hash_hits": hit_hash,
            "array_hits": hit_arr,
            "speedup_x": ((t4 - t3) / (t2 - t1)) if (t2 - t1) > 0 else float("inf"),
        }


# ----------------------------
# CLI Menu (Q1-3)
# ----------------------------
def print_menu() -> None:
    print("\n=== Baby Shop Inventory (Hash Table: Separate Chaining) ===")
    print("1) Preload sample data")
    print("2) Insert product")
    print("3) Search product (SKU or trailing digits)")
    print("4) Edit product (optional)")
    print("5) Delete product (optional)")
    print("6) List all products")
    print("7) Run performance experiment (HashTable vs 1D array)")
    print("0) Exit")


def input_product() -> Product:
    sku = input("SKU (unique): ").strip().upper()
    name = input("Name: ").strip()
    category = input("Category: ").strip()
    price = float(input("Price: ").strip())
    stock = int(input("Stock: ").strip())
    return Product(sku, name, category, price, stock)


def main() -> None:
    sys.setrecursionlimit(10_000)
    inv = InventorySystem(capacity=23)

    while True:
        print_menu()
        choice = input("Select an option: ").strip()

        if choice == "1":
            inv.preload()
            print("Sample data inserted. Count:", len(inv.list_products()))

        elif choice == "2":
            try:
                p = input_product()
                inv.insert_product(p)
                print("Inserted:", p)
            except Exception as e:
                print("Input error:", e)

        elif choice == "3":
            q = input("Enter full SKU or trailing digits: ").strip()
            matches = inv.search_flexible(q)
            if not matches:
                print("Not found.")
            elif len(matches) == 1:
                print("Found:", matches[0])
            else:
                print(f"Multiple matches ({len(matches)}):")
                for p in matches:
                    print("-", p)

        elif choice == "4":
            sku = input("SKU to edit: ").strip().upper()
            p = inv.search_product(sku)
            if not p:
                print("Not found.")
                continue
            print("Current:", p)
            new_name = input("New name (Enter to skip): ").strip()
            new_price = input("New price (Enter to skip): ").strip()
            new_stock = input("New stock (Enter to skip): ").strip()
            changes = {}
            if new_name:  changes["name"] = new_name
            if new_price: changes["price"] = float(new_price)
            if new_stock: changes["stock"] = int(new_stock)
            print("Edit", "OK" if inv.edit_product(sku, **changes) else "Failed")

        elif choice == "5":
            sku = input("SKU to delete: ").strip().upper()
            print("Delete", "OK" if inv.delete_product(sku) else "Failed")

        elif choice == "6":
            items = inv.list_products()
            if not items:
                print("(empty)")
            else:
                for p in items:
                    print("-", p)

        elif choice == "7":
            try:
                n = int(input("Dataset size n (default 20000): ") or "20000")
                q = int(input("Lookup count (default 5000): ") or "5000")
            except Exception:
                n, q = 20000, 5000
            print("Running experiment...")
            res = inv.performance_experiment(n=n, lookups=q)
            print("\n--- Experiment Results ---")
            for k, v in res.items():
                print(f"{k}: {v}")
            # also write to a file for report convenience
            with open("aa_q1_results.txt", "w", encoding="utf-8") as f:
                for k, v in res.items():
                    f.write(f"{k}: {v}\n")
            print("Results saved to aa_q1_results.txt")

        elif choice == "0":
            print("Bye!")
            break

        else:
            print("Invalid option. Try again.")


if __name__ == "__main__":
    main()
