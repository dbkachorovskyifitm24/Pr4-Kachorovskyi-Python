import threading
import time
import random


class BankAccount:
    def __init__(self, balance: float = 0.0):
        self.balance = balance
        self.transaction_count = 0

    def deposit(self, amount: float) -> None:
        current = self.balance
        time.sleep(random.uniform(0.0001, 0.001))
        self.balance = current + amount
        self.transaction_count += 1

    def withdraw(self, amount: float) -> bool:
        current = self.balance
        time.sleep(random.uniform(0.0001, 0.001))
        if current < amount:
            return False
        self.balance = current - amount
        self.transaction_count += 1
        return True


class SafeBankAccount:
    def __init__(self, balance: float = 0.0):
        self.balance = balance
        self.transaction_count = 0
        self._lock = threading.Lock()

    def deposit(self, amount: float) -> None:
        with self._lock:
            current = self.balance
            time.sleep(random.uniform(0.0001, 0.001))
            self.balance = current + amount
            self.transaction_count += 1

    def withdraw(self, amount: float) -> bool:
        with self._lock:
            current = self.balance
            time.sleep(random.uniform(0.0001, 0.001))
            if current < amount:
                return False
            self.balance = current - amount
            self.transaction_count += 1
            return True


def run_transactions(account, num_threads: int, amount: float):
    def worker():
        for _ in range(10):
            account.deposit(amount)

    threads = [threading.Thread(target=worker) for _ in range(num_threads)]
    for t in threads:
        t.start()
    for t in threads:
        t.join()


def main():
    num_threads = 10
    amount = 100.0
    expected = num_threads * 10 * amount

    print("=== Без синхронізації (race condition) ===")
    unsafe_account = BankAccount(balance=0.0)
    run_transactions(unsafe_account, num_threads, amount)
    print(f"Очікуваний баланс:  {expected:.2f}")
    print(f"Фактичний баланс:   {unsafe_account.balance:.2f}")
    print(f"Транзакцій:         {unsafe_account.transaction_count}")
    race = abs(expected - unsafe_account.balance) > 0.01
    print(f"Race condition:     {'ВИЯВЛЕНО' if race else 'не виявлено'}\n")

    print("=== З Lock (безпечна версія) ===")
    safe_account = SafeBankAccount(balance=0.0)
    run_transactions(safe_account, num_threads, amount)
    print(f"Очікуваний баланс:  {expected:.2f}")
    print(f"Фактичний баланс:   {safe_account.balance:.2f}")
    print(f"Транзакцій:         {safe_account.transaction_count}")
    ok = abs(expected - safe_account.balance) < 0.01
    print(f"Результат:          {'КОРЕКТНО' if ok else 'ПОМИЛКА'}")


if __name__ == "__main__":
    main()